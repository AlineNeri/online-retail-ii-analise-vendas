WITH transacoes_classificadas AS (
    SELECT
        strftime('%Y', invoice_date) AS year,
        invoice,
        customer_id,
        quantity,
        unit_price,
        CASE
            WHEN invoice NOT LIKE 'C%'
                AND quantity > 0
                AND unit_price > 0
            THEN 1
            ELSE 0
        END AS is_sale,
        CASE
            WHEN invoice LIKE 'C%' OR quantity < 0
            THEN 1
            ELSE 0
        END AS is_return
    FROM transactions
),
resumo_anual AS (
    SELECT
        year,
        COUNT(DISTINCT CASE WHEN is_sale = 1 THEN invoice END) AS orders,
        SUM(
            CASE WHEN is_sale = 1 THEN quantity * unit_price ELSE 0 END
        ) AS revenue_gbp,
        SUM(CASE WHEN is_sale = 1 THEN quantity ELSE 0 END) AS units_sold,
        COUNT(DISTINCT CASE WHEN is_sale = 1 THEN customer_id END)
            AS known_customers,
        COUNT(DISTINCT CASE WHEN invoice LIKE 'C%' THEN invoice END)
            AS canceled_invoices,
        SUM(CASE WHEN is_return = 1 THEN ABS(quantity) ELSE 0 END)
            AS return_units,
        SUM(
            CASE
                WHEN is_return = 1 THEN ABS(quantity * unit_price)
                ELSE 0
            END
        ) AS return_value_gbp
    FROM transacoes_classificadas
    GROUP BY year
),
resumo_total AS (
    SELECT
        'Todos' AS year,
        COUNT(DISTINCT CASE WHEN is_sale = 1 THEN invoice END) AS orders,
        SUM(
            CASE WHEN is_sale = 1 THEN quantity * unit_price ELSE 0 END
        ) AS revenue_gbp,
        SUM(CASE WHEN is_sale = 1 THEN quantity ELSE 0 END) AS units_sold,
        COUNT(DISTINCT CASE WHEN is_sale = 1 THEN customer_id END)
            AS known_customers,
        COUNT(DISTINCT CASE WHEN invoice LIKE 'C%' THEN invoice END)
            AS canceled_invoices,
        SUM(CASE WHEN is_return = 1 THEN ABS(quantity) ELSE 0 END)
            AS return_units,
        SUM(
            CASE
                WHEN is_return = 1 THEN ABS(quantity * unit_price)
                ELSE 0
            END
        ) AS return_value_gbp
    FROM transacoes_classificadas
)
SELECT
    year,
    orders,
    ROUND(revenue_gbp, 2) AS revenue_gbp,
    units_sold,
    known_customers,
    ROUND(revenue_gbp / NULLIF(orders, 0), 2) AS average_ticket_gbp,
    canceled_invoices,
    return_units,
    ROUND(return_value_gbp, 2) AS return_value_gbp
FROM resumo_total
UNION ALL
SELECT
    year,
    orders,
    ROUND(revenue_gbp, 2) AS revenue_gbp,
    units_sold,
    known_customers,
    ROUND(revenue_gbp / NULLIF(orders, 0), 2) AS average_ticket_gbp,
    canceled_invoices,
    return_units,
    ROUND(return_value_gbp, 2) AS return_value_gbp
FROM resumo_anual
ORDER BY year;
