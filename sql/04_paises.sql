WITH vendas AS (
    SELECT
        strftime('%Y', invoice_date) AS year,
        country,
        invoice,
        customer_id,
        quantity,
        unit_price
    FROM transactions
    WHERE invoice NOT LIKE 'C%'
        AND quantity > 0
        AND unit_price > 0
),
desempenho_anual AS (
    SELECT
        year,
        country,
        COUNT(DISTINCT invoice) AS orders,
        COUNT(DISTINCT customer_id) AS known_customers,
        SUM(quantity) AS units_sold,
        SUM(quantity * unit_price) AS revenue_gbp
    FROM vendas
    GROUP BY year, country
),
desempenho_total AS (
    SELECT
        'Todos' AS year,
        country,
        COUNT(DISTINCT invoice) AS orders,
        COUNT(DISTINCT customer_id) AS known_customers,
        SUM(quantity) AS units_sold,
        SUM(quantity * unit_price) AS revenue_gbp
    FROM vendas
    GROUP BY country
)
SELECT
    year,
    country,
    orders,
    known_customers,
    units_sold,
    ROUND(revenue_gbp, 2) AS revenue_gbp
FROM desempenho_total
UNION ALL
SELECT
    year,
    country,
    orders,
    known_customers,
    units_sold,
    ROUND(revenue_gbp, 2) AS revenue_gbp
FROM desempenho_anual
ORDER BY year, revenue_gbp DESC;
