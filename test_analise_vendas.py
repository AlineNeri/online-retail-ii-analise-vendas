import unittest

import pandas as pd

import analise_vendas


def make_source_data():
    return pd.DataFrame(
        [
            [1001, "A", "Produto A", 2, "2010-01-02", 10.0, 10001, "United Kingdom"],
            [1001, "A", "Produto A", 2, "2010-01-02", 10.0, 10001, "United Kingdom"],
            [1001, "P-B", "Produto B", 1, "2010-01-02", 5.0, 10001, "United Kingdom"],
            [1001, "M", "Manual", 1, "2010-01-02", 100.0, 10001, "United Kingdom"],
            [1002, "A", "Produto A", 1, "2010-02-03", 20.0, None, "France"],
            ["C1002", "A", "Produto A", -1, "2010-02-04", 20.0, None, "France"],
            [1003, "C", None, 1, "2010-02-04", 0.0, None, "United Kingdom"],
            [1004, "D", "Produto D", 0, "2010-02-05", 5.0, 10002, "United Kingdom"],
            [1005, "E", "Produto E", 1, "2010-02-06", -1.0, 10003, "United Kingdom"],
        ],
        columns=[
            "Invoice",
            "StockCode",
            "Description",
            "Quantity",
            "InvoiceDate",
            "Price",
            "Customer ID",
            "Country",
        ],
    )


class RetailDataTests(unittest.TestCase):
    def setUp(self):
        raw_data = make_source_data()
        self.data, self.report = analise_vendas.clean_data(raw_data)

    def test_cleans_duplicates_and_invalid_rows_without_dropping_missing_customers(self):
        self.assertEqual(len(self.data), 6)
        self.assertEqual(self.report["duplicatas_exatas_removidas"], 1)
        self.assertEqual(self.report["registros_invalidos_removidos"], 2)
        self.assertEqual(self.report["identificadores_de_cliente_ausentes"], 3)
        self.assertEqual(self.report["linhas_com_preco_zero"], 1)
        self.assertTrue(self.data["customer_id"].isna().any())

    def test_sql_separates_sales_from_cancellations_and_returns(self):
        results = analise_vendas.run_sql_queries(self.data)
        annual = results["anual"].loc[lambda rows: rows["year"] == "Todos"].iloc[0]
        monthly = results["mensal"]
        february = monthly.loc[monthly["month"] == "2010-02"].iloc[0]
        january = monthly.loc[monthly["month"] == "2010-01"].iloc[0]

        self.assertEqual(annual["orders"], 2)
        self.assertEqual(annual["units_sold"], 5)
        self.assertEqual(annual["known_customers"], 1)
        self.assertEqual(annual["canceled_invoices"], 1)
        self.assertEqual(annual["return_units"], 1)
        self.assertAlmostEqual(annual["revenue_gbp"], 145.0)
        self.assertAlmostEqual(annual["return_value_gbp"], 20.0)
        self.assertTrue(pd.isna(january["revenue_change_pct"]))
        self.assertAlmostEqual(february["revenue_change_pct"], -84.0)

    def test_product_and_country_queries_reconcile_to_sales_revenue(self):
        results = analise_vendas.run_sql_queries(self.data)
        products = results["produtos"]
        countries = results["paises"]
        all_products = products.loc[products["year"] == "Todos"]
        all_countries = countries.loc[countries["year"] == "Todos"]

        self.assertEqual(all_products.iloc[0]["stock_code"], "A")
        self.assertEqual(all_countries.iloc[0]["country"], "United Kingdom")
        self.assertNotIn("Manual", all_products["description"].tolist())
        self.assertAlmostEqual(all_products["revenue_gbp"].sum(), 45.0)
        self.assertAlmostEqual(all_countries["revenue_gbp"].sum(), 145.0)


if __name__ == "__main__":
    unittest.main()
