WITH codigos_de_servico AS (
    SELECT 'M' AS stock_code
    UNION ALL SELECT 'DOT'
    UNION ALL SELECT 'POST'
    UNION ALL SELECT 'AMAZONFEE'
    UNION ALL SELECT 'C2'
    UNION ALL SELECT 'B'
    UNION ALL SELECT 'ADJUST'
    UNION ALL SELECT 'ADJUST2'
    UNION ALL SELECT 'BANK CHARGES'
    UNION ALL SELECT 'D'
    UNION ALL SELECT 'S'
    UNION ALL SELECT 'TEST001'
    UNION ALL SELECT 'TEST002'
),
vendas AS (
    SELECT
        strftime('%Y', invoice_date) AS year,
        stock_code,
        COALESCE(description, 'Descrição não informada') AS description,
        invoice,
        quantity,
        unit_price
    FROM transactions
    WHERE invoice NOT LIKE 'C%'
        AND quantity > 0
        AND unit_price > 0
        AND UPPER(stock_code) NOT IN (
            SELECT stock_code FROM codigos_de_servico
        )
        AND UPPER(stock_code) NOT LIKE 'GIFT%'
),
desempenho_anual AS (
    SELECT
        year,
        stock_code,
        description,
        COUNT(DISTINCT invoice) AS orders,
        SUM(quantity) AS units_sold,
        SUM(quantity * unit_price) AS revenue_gbp
    FROM vendas
    GROUP BY year, stock_code, description
),
desempenho_total AS (
    SELECT
        'Todos' AS year,
        stock_code,
        description,
        COUNT(DISTINCT invoice) AS orders,
        SUM(quantity) AS units_sold,
        SUM(quantity * unit_price) AS revenue_gbp
    FROM vendas
    GROUP BY stock_code, description
)
SELECT
    year,
    stock_code,
    description,
    orders,
    units_sold,
    ROUND(revenue_gbp, 2) AS revenue_gbp
FROM desempenho_total
UNION ALL
SELECT
    year,
    stock_code,
    description,
    orders,
    units_sold,
    ROUND(revenue_gbp, 2) AS revenue_gbp
FROM desempenho_anual
ORDER BY year, revenue_gbp DESC;
