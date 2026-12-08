WITH resumo_mensal AS (
    SELECT
        strftime('%Y-%m', invoice_date) AS month,
        COUNT(
            DISTINCT CASE
                WHEN invoice NOT LIKE 'C%'
                    AND quantity > 0
                    AND unit_price > 0
                THEN invoice
            END
        ) AS orders,
        SUM(
            CASE
                WHEN invoice NOT LIKE 'C%'
                    AND quantity > 0
                    AND unit_price > 0
                THEN quantity
                ELSE 0
            END
        ) AS units_sold,
        SUM(
            CASE
                WHEN invoice NOT LIKE 'C%'
                    AND quantity > 0
                    AND unit_price > 0
                THEN quantity * unit_price
                ELSE 0
            END
        ) AS revenue_gbp,
        COUNT(
            DISTINCT CASE
                WHEN invoice NOT LIKE 'C%'
                    AND quantity > 0
                    AND unit_price > 0
                THEN customer_id
            END
        ) AS known_customers,
        COUNT(
            DISTINCT CASE WHEN invoice LIKE 'C%' THEN invoice END
        ) AS canceled_invoices,
        SUM(
            CASE
                WHEN invoice LIKE 'C%' OR quantity < 0
                THEN ABS(quantity)
                ELSE 0
            END
        ) AS return_units,
        SUM(
            CASE
                WHEN invoice LIKE 'C%' OR quantity < 0
                THEN ABS(quantity * unit_price)
                ELSE 0
            END
        ) AS return_value_gbp
    FROM transactions
    GROUP BY strftime('%Y-%m', invoice_date)
),
comparacao_mensal AS (
    SELECT
        *,
        LAG(revenue_gbp) OVER (ORDER BY month) AS previous_month_revenue
    FROM resumo_mensal
)
SELECT
    month,
    orders,
    units_sold,
    ROUND(revenue_gbp, 2) AS revenue_gbp,
    known_customers,
    canceled_invoices,
    return_units,
    ROUND(return_value_gbp, 2) AS return_value_gbp,
    ROUND(
        100.0 * (revenue_gbp - previous_month_revenue)
            / NULLIF(previous_month_revenue, 0),
        2
    ) AS revenue_change_pct
FROM comparacao_mensal
ORDER BY month;
