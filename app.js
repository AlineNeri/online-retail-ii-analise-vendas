const currency = new Intl.NumberFormat("en-GB", {
  style: "currency",
  currency: "GBP"
});
const number = new Intl.NumberFormat("pt-BR");
const percentage = new Intl.NumberFormat("pt-BR", {
  style: "percent",
  maximumFractionDigits: 1
});

let dashboardData;

const elements = {
  countryTable: document.querySelector("#country-table-body"),
  dataError: document.querySelector("#data-error"),
  exportButton: document.querySelector("#export-button"),
  monthlyCount: document.querySelector("#monthly-count"),
  monthlyTable: document.querySelector("#monthly-table-body"),
  orders: document.querySelector("#orders-value"),
  productCount: document.querySelector("#product-count"),
  productDisplayNote: document.querySelector("#product-display-note"),
  productFilter: document.querySelector("#product-filter"),
  productTable: document.querySelector("#product-table-body"),
  revenue: document.querySelector("#revenue-value"),
  ticket: document.querySelector("#ticket-value"),
  units: document.querySelector("#units-value"),
  yearFilter: document.querySelector("#year-filter")
};

function formatCurrency(value) {
  return currency.format(value);
}

function createCell(value, className = "") {
  const cell = document.createElement("td");
  cell.textContent = value;

  if (className) {
    cell.className = className;
  }

  return cell;
}

function appendRow(tableBody, values) {
  const row = document.createElement("tr");
  values.forEach(([value, className]) => row.append(createCell(value, className)));
  tableBody.append(row);
}

function renderYearOptions() {
  const years = dashboardData.anual
    .map((row) => row.year)
    .filter((year) => year !== "Todos")
    .sort();

  years.forEach((year) => {
    const option = document.createElement("option");
    option.value = year;
    option.textContent = year;
    elements.yearFilter.append(option);
  });
}

function getSelectedYear() {
  return elements.yearFilter.value;
}

function renderSummary(year) {
  const summary = dashboardData.anual.find((row) => row.year === year);

  if (!summary) {
    throw new Error(`Não há resumo disponível para o ano ${year}.`);
  }

  elements.revenue.textContent = formatCurrency(summary.revenue_gbp);
  elements.orders.textContent = number.format(summary.orders);
  elements.ticket.textContent = formatCurrency(summary.average_ticket_gbp);
  elements.units.textContent = number.format(summary.units_sold);
}

function renderMonthlySummary(year) {
  const rows = dashboardData.mensal.filter(
    (row) => year === "Todos" || row.month.startsWith(year)
  );
  elements.monthlyTable.replaceChildren();
  elements.monthlyCount.textContent = `${number.format(rows.length)} ${
    rows.length === 1 ? "mês" : "meses"
  }`;

  rows.forEach((row) => {
    const change = row.revenue_change_pct === null
      ? "—"
      : percentage.format(row.revenue_change_pct / 100);
    appendRow(elements.monthlyTable, [
      [row.month],
      [number.format(row.orders), "numeric"],
      [number.format(row.units_sold), "numeric"],
      [formatCurrency(row.revenue_gbp), "numeric sale-total"],
      [change, "numeric"],
      [number.format(row.canceled_invoices), "numeric"],
      [formatCurrency(row.return_value_gbp), "numeric"]
    ]);
  });
}

function getFilteredProducts(year) {
  const query = elements.productFilter.value.trim().toLocaleLowerCase("pt-BR");

  return dashboardData.produtos
    .filter((row) => row.year === year)
    .filter((row) => {
      const searchableText = `${row.stock_code} ${row.description}`
        .toLocaleLowerCase("pt-BR");
      return searchableText.includes(query);
    })
    .sort((first, second) => second.revenue_gbp - first.revenue_gbp);
}

function renderProducts(year) {
  const products = getFilteredProducts(year);
  const displayedProducts = products.slice(0, 100);
  elements.productTable.replaceChildren();
  elements.productCount.textContent = `${number.format(products.length)} ${
    products.length === 1 ? "produto" : "produtos"
  }`;
  elements.productDisplayNote.textContent =
    `Exibindo ${number.format(displayedProducts.length)} de ${number.format(products.length)}.`;

  if (displayedProducts.length === 0) {
    const row = document.createElement("tr");
    const cell = createCell("Nenhum produto encontrado para esta busca.");
    cell.colSpan = 6;
    cell.className = "empty-cell";
    row.append(cell);
    elements.productTable.append(row);
    return;
  }

  displayedProducts.forEach((product, index) => {
    appendRow(elements.productTable, [
      [number.format(index + 1), "row-number"],
      [product.stock_code, "order-id"],
      [product.description],
      [number.format(product.orders), "numeric"],
      [number.format(product.units_sold), "numeric"],
      [formatCurrency(product.revenue_gbp), "numeric sale-total"]
    ]);
  });
}

function renderCountries(year) {
  const countries = dashboardData.paises
    .filter((row) => row.year === year)
    .sort((first, second) => second.revenue_gbp - first.revenue_gbp)
    .slice(0, 10);
  elements.countryTable.replaceChildren();

  countries.forEach((country, index) => {
    appendRow(elements.countryTable, [
      [number.format(index + 1), "row-number"],
      [country.country],
      [number.format(country.orders), "numeric"],
      [number.format(country.known_customers), "numeric"],
      [number.format(country.units_sold), "numeric"],
      [formatCurrency(country.revenue_gbp), "numeric sale-total"]
    ]);
  });
}

function updateDashboard() {
  const year = getSelectedYear();
  renderSummary(year);
  renderMonthlySummary(year);
  renderProducts(year);
  renderCountries(year);
}

function escapeCsvValue(value) {
  return `"${String(value).replace(/"/g, '""')}"`;
}

function exportProducts() {
  const headers = ["Código", "Produto", "Pedidos", "Unidades vendidas", "Receita (GBP)"];
  const rows = getFilteredProducts(getSelectedYear()).map((product) => [
    product.stock_code,
    product.description,
    product.orders,
    product.units_sold,
    product.revenue_gbp.toFixed(2).replace(".", ",")
  ]);
  const csv = [headers, ...rows]
    .map((row) => row.map(escapeCsvValue).join(";"))
    .join("\r\n");
  const file = new Blob(["\uFEFF", csv], { type: "text/csv;charset=utf-8" });
  const downloadUrl = URL.createObjectURL(file);
  const link = document.createElement("a");

  link.href = downloadUrl;
  link.download = `online-retail-produtos-${getSelectedYear().toLowerCase()}.csv`;
  link.click();
  window.setTimeout(() => URL.revokeObjectURL(downloadUrl), 1000);
}

function validateDashboardData(data) {
  const requiredSections = ["anual", "mensal", "produtos", "paises"];
  const missingSections = requiredSections.filter((section) => !Array.isArray(data[section]));

  if (missingSections.length > 0) {
    throw new Error(`Seções ausentes nos dados do painel: ${missingSections.join(", ")}.`);
  }
}

async function initializeDashboard() {
  try {
    const response = await fetch("data/dashboard.json");

    if (!response.ok) {
      throw new Error(`Não foi possível abrir os dados do painel (HTTP ${response.status}).`);
    }

    dashboardData = await response.json();
    validateDashboardData(dashboardData);
    renderYearOptions();
    elements.yearFilter.addEventListener("change", updateDashboard);
    elements.productFilter.addEventListener("input", updateDashboard);
    elements.exportButton.addEventListener("click", exportProducts);
    updateDashboard();
  } catch (error) {
    elements.dataError.hidden = false;
    elements.dataError.textContent =
      `Erro ao carregar a análise: ${error.message} ` +
      "Execute `python download_data.py` e depois `python analise_vendas.py`.";
    console.error("Falha ao carregar os dados da análise.", error);
  }
}

initializeDashboard();
