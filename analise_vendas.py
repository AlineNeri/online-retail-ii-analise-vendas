import json
from pathlib import Path
import sqlite3

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent
SOURCE_FILE = PROJECT_DIR / "data" / "raw" / "online_retail_II.xlsx"
OUTPUT_DIR = PROJECT_DIR / "data"
CHART_DIR = PROJECT_DIR / "graficos"
SQL_DIR = PROJECT_DIR / "sql"

COLUMN_RENAMES = {
    "Invoice": "invoice",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_date",
    "Price": "unit_price",
    "Customer ID": "customer_id",
    "Country": "country",
}
REQUIRED_COLUMNS = (
    "invoice",
    "stock_code",
    "quantity",
    "invoice_date",
    "unit_price",
    "country",
)
SQL_QUERIES = {
    "mensal": "01_resumo_mensal.sql",
    "anual": "02_resumo_anual.sql",
    "produtos": "03_produtos.sql",
    "paises": "04_paises.sql",
}
PALETTE = ["#88A994", "#B9A9CC", "#E6B99E", "#A9C6D2", "#D5C98F", "#C6A7A7"]


def clean_data(raw_data):
    """Normalize source columns and remove invalid or exact duplicate rows."""
    missing_columns = sorted(set(COLUMN_RENAMES) - set(raw_data.columns))
    if missing_columns:
        raise ValueError(
            f"Colunas obrigatórias ausentes na fonte: {', '.join(missing_columns)}"
        )

    data = raw_data.rename(columns=COLUMN_RENAMES).copy()
    rows_read = len(data)

    for column in ("invoice", "stock_code", "description", "country"):
        data[column] = data[column].astype("string").str.strip()
        data[column] = data[column].replace("", pd.NA)

    data["invoice"] = data["invoice"].str.replace(
        r"^(\d+)\.0$", r"\1", regex=True
    )
    data["invoice_date"] = pd.to_datetime(data["invoice_date"], errors="coerce")
    data["quantity"] = pd.to_numeric(data["quantity"], errors="coerce")
    data["unit_price"] = pd.to_numeric(data["unit_price"], errors="coerce")

    customer_ids = pd.to_numeric(data["customer_id"], errors="coerce")
    customer_ids = customer_ids.mask(customer_ids.mod(1).ne(0))
    data["customer_id"] = customer_ids.astype("Int64")

    invalid_rows = data[list(REQUIRED_COLUMNS)].isna().any(axis=1)
    invalid_rows |= data["quantity"].eq(0) | data["unit_price"].lt(0)
    invalid_count = int(invalid_rows.sum())
    data = data.loc[~invalid_rows].copy()

    duplicate_count = int(data.duplicated().sum())
    data = data.drop_duplicates().copy()

    if data.empty:
        raise ValueError("Não há registros válidos para analisar.")

    cancellation_invoice = data["invoice"].str.startswith("C", na=False)
    quality_report = {
        "registros_lidos": rows_read,
        "registros_invalidos_removidos": invalid_count,
        "duplicatas_exatas_removidas": duplicate_count,
        "registros_validos": len(data),
        "descricoes_ausentes": int(data["description"].isna().sum()),
        "identificadores_de_cliente_ausentes": int(data["customer_id"].isna().sum()),
        "linhas_com_preco_zero": int(data["unit_price"].eq(0).sum()),
        "faturas_de_cancelamento": int(data.loc[cancellation_invoice, "invoice"].nunique()),
        "linhas_com_quantidade_negativa": int(data["quantity"].lt(0).sum()),
    }
    return data, quality_report


def load_and_clean_data():
    """Read both UCI workbook sheets and return cleaned transactions."""
    if not SOURCE_FILE.is_file():
        raise FileNotFoundError(
            "Arquivo UCI não encontrado. Execute `python download_data.py` primeiro."
        )

    sheets = pd.read_excel(SOURCE_FILE, sheet_name=None)
    raw_data = pd.concat(sheets.values(), ignore_index=True)
    return clean_data(raw_data)


def run_sql_queries(data):
    """Run the portfolio queries against the cleaned transactions in SQLite."""
    results = {}

    with sqlite3.connect(":memory:") as connection:
        data.to_sql("transactions", connection, index=False, if_exists="replace")

        for name, filename in SQL_QUERIES.items():
            query = (SQL_DIR / filename).read_text(encoding="utf-8")
            results[name] = pd.read_sql_query(query, connection)

    return results


def format_currency(value):
    return f"£{value:,.2f}"


def format_integer(value):
    return f"{int(value):,}".replace(",", ".")


def format_currency_tick(value, _position):
    return f"£{value:,.0f}"


def save_bar_chart(series, title, y_label, filename):
    colors = [PALETTE[index % len(PALETTE)] for index in range(len(series))]
    axis = series.plot(kind="bar", color=colors, figsize=(10, 5), width=0.72)
    axis.set_title(title, loc="left", fontsize=14, fontweight="bold", color="#34443b")
    axis.set_xlabel("")
    axis.set_ylabel(y_label)
    axis.grid(axis="y", alpha=0.2)
    axis.set_axisbelow(True)
    axis.spines[["top", "right"]].set_visible(False)
    axis.tick_params(axis="x", labelrotation=35)
    if "GBP" in y_label:
        axis.yaxis.set_major_formatter(FuncFormatter(format_currency_tick))
    plt.tight_layout()
    plt.savefig(CHART_DIR / filename, dpi=160, bbox_inches="tight")
    plt.close()


def save_horizontal_bar_chart(series, title, x_label, filename):
    series = series.sort_values()
    colors = [PALETTE[index % len(PALETTE)] for index in range(len(series))]
    axis = series.plot(
        kind="barh",
        color=colors,
        figsize=(10, 6),
        width=0.72,
    )
    axis.set_title(title, loc="left", fontsize=14, fontweight="bold", color="#34443b")
    axis.set_xlabel(x_label)
    axis.set_ylabel("")
    axis.grid(axis="x", alpha=0.2)
    axis.set_axisbelow(True)
    axis.spines[["top", "right"]].set_visible(False)
    if "GBP" in x_label:
        axis.xaxis.set_major_formatter(FuncFormatter(format_currency_tick))
    plt.tight_layout()
    plt.savefig(CHART_DIR / filename, dpi=160, bbox_inches="tight")
    plt.close()


def write_dashboard_data(results):
    OUTPUT_DIR.mkdir(exist_ok=True)
    dashboard_data = {
        name: json.loads(results[name].to_json(orient="records"))
        for name in ("anual", "mensal", "produtos", "paises")
    }
    output_file = OUTPUT_DIR / "dashboard.json"
    output_file.write_text(
        json.dumps(dashboard_data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return output_file


def analyze(data, quality_report):
    CHART_DIR.mkdir(exist_ok=True)
    results = run_sql_queries(data)
    annual = results["anual"]
    monthly = results["mensal"]
    products = results["produtos"]
    countries = results["paises"]

    all_years = annual.loc[annual["year"] == "Todos"].iloc[0]
    best_month = monthly.loc[monthly["revenue_gbp"].idxmax()]
    top_product = products.loc[products["year"] == "Todos"].iloc[0]
    top_country = countries.loc[countries["year"] == "Todos"].iloc[0]

    print("QUALIDADE DOS DADOS")
    for label, value in quality_report.items():
        print(f"- {label.replace('_', ' ').capitalize()}: {format_integer(value)}")

    print("\nRESUMO DO PERÍODO")
    print(
        "- Valor registrado em linhas positivas: "
        f"{format_currency(all_years['revenue_gbp'])}"
    )
    print(f"- Pedidos válidos: {format_integer(all_years['orders'])}")
    print(f"- Unidades vendidas: {format_integer(all_years['units_sold'])}")
    print(f"- Ticket médio: {format_currency(all_years['average_ticket_gbp'])}")
    print(f"- Clientes identificados: {format_integer(all_years['known_customers'])}")
    print(
        f"- Faturas de cancelamento: {format_integer(all_years['canceled_invoices'])}"
    )
    print(
        "- Valor associado a cancelamentos/devoluções: "
        f"{format_currency(all_years['return_value_gbp'])}"
    )

    print("\nPRINCIPAIS RESULTADOS")
    print(
        f"- Mês com maior valor registrado: {best_month['month']} "
        f"({format_currency(best_month['revenue_gbp'])})."
    )
    print(
        f"- Produto com maior receita: {top_product['description']} "
        f"({format_currency(top_product['revenue_gbp'])})."
    )
    print(
        f"- País com maior receita: {top_country['country']} "
        f"({format_currency(top_country['revenue_gbp'])})."
    )
    print(f"- Consultas SQL executadas: {len(SQL_QUERIES)}")

    monthly_revenue = monthly.set_index("month")["revenue_gbp"]
    top_products = products.loc[products["year"] == "Todos"].head(10).copy()
    product_labels = (
        top_products["stock_code"].astype(str)
        + " · "
        + top_products["description"].map(
            lambda name: f"{name[:24]}…" if len(name) > 24 else name
        )
    )
    top_countries = countries.loc[countries["year"] == "Todos"].head(10)
    returns = monthly.set_index("month")["return_value_gbp"]

    save_bar_chart(
        monthly_revenue,
        "Receita de vendas por mês",
        "Receita (GBP)",
        "receita_mensal.png",
    )
    save_horizontal_bar_chart(
        pd.Series(top_products["revenue_gbp"].to_numpy(), index=product_labels),
        "10 produtos com maior receita",
        "Receita (GBP)",
        "top_produtos.png",
    )
    save_bar_chart(
        top_countries.set_index("country")["revenue_gbp"],
        "10 países com maior receita",
        "Receita (GBP)",
        "top_paises.png",
    )
    save_bar_chart(
        returns,
        "Valor associado a cancelamentos e devoluções",
        "Valor (GBP)",
        "cancelamentos_devolucoes.png",
    )

    dashboard_file = write_dashboard_data(results)
    print(f"\nDados agregados do painel: {dashboard_file}")
    print(f"Gráficos salvos em: {CHART_DIR}")
    print(
        "\nLimitações: a base é histórica e do Reino Unido; valores estão em GBP. "
        "Ela não contém custos, então não permite calcular lucro ou margem. "
        "Cancelamentos e devoluções são exibidos separadamente da receita de vendas."
    )


def main():
    data, quality_report = load_and_clean_data()
    analyze(data, quality_report)


if __name__ == "__main__":
    main()
