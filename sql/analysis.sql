
-- E-commerce Sales & Customer Analytics
-- Source: UCI Online Retail Dataset


-- 01. Overall Business KPIs

SELECT
    ROUND(SUM(revenue), 2) AS gross_revenue,
    COUNT(DISTINCT invoice_no) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    SUM(quantity) AS total_units,
    ROUND(
            SUM(revenue) / COUNT(DISTINCT invoice_no),
            2
    ) AS average_order_value
FROM sales;


-- 02. Monthly Sales Performance

SELECT
    year_month,
    ROUND(SUM(revenue), 2) AS revenue,
    COUNT(DISTINCT invoice_no) AS orders,
    SUM(quantity) AS units_sold,
    ROUND(
            SUM(revenue) / COUNT(DISTINCT invoice_no),
            2
    ) AS average_order_value
FROM sales
GROUP BY year_month
ORDER BY year_month;


-- 03. Month-over-Month Revenue Growth

WITH monthly_revenue AS (
    SELECT
        year_month,
        SUM(revenue) AS revenue
    FROM sales
    WHERE year_month != '2011-12'
GROUP BY year_month
    ),

    previous_month AS (
SELECT
    year_month,
    revenue,
    LAG(revenue) OVER (
    ORDER BY year_month
    ) AS previous_revenue
FROM monthly_revenue
    )

SELECT
    year_month,
    ROUND(revenue, 2) AS revenue,
    ROUND(previous_revenue, 2) AS previous_revenue,
    ROUND(
            (revenue - previous_revenue)
                * 100.0 / NULLIF(previous_revenue, 0),
            2
    ) AS growth_pct
FROM previous_month
ORDER BY year_month;


-- 04. Top 10 Products by Revenue

SELECT
    stock_code,
    MIN(description) AS display_name,
    ROUND(SUM(revenue), 2) AS revenue,
    SUM(quantity) AS units_sold
FROM sales
WHERE is_merchandise = 1
GROUP BY stock_code
ORDER BY revenue DESC
    LIMIT 10;


-- 05. Revenue Share by Country

SELECT
    country,
    ROUND(SUM(revenue), 2) AS revenue,
    COUNT(DISTINCT invoice_no) AS orders,
    ROUND(
            SUM(revenue) * 100.0 /
            (SELECT SUM(revenue) FROM sales),
            2
    ) AS revenue_share_pct
FROM sales
GROUP BY country
ORDER BY revenue DESC;


-- 06. Top 10 Customers by Revenue

SELECT
    customer_id,
    COUNT(DISTINCT invoice_no) AS orders,
    ROUND(SUM(revenue), 2) AS total_spending,
    ROUND(
            SUM(revenue) / COUNT(DISTINCT invoice_no),
            2
    ) AS average_order_value
FROM customer_sales
GROUP BY customer_id
ORDER BY total_spending DESC
    LIMIT 10;


-- 07. Repeat Purchase Rate

WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(DISTINCT invoice_no) AS orders
    FROM customer_sales
    GROUP BY customer_id
)

SELECT
    COUNT(*) AS total_customers,
    SUM(
            CASE WHEN orders > 1 THEN 1 ELSE 0 END
    ) AS repeat_customers,
    SUM(
            CASE WHEN orders = 1 THEN 1 ELSE 0 END
    ) AS one_time_customers,
    ROUND(
            SUM(
                    CASE WHEN orders > 1 THEN 1 ELSE 0 END
            ) * 100.0 / COUNT(*),
            2
    ) AS repeat_purchase_rate_pct
FROM customer_orders;


-- 08. Monthly Return Value Analysis

WITH monthly_sales AS (
    SELECT
        year_month,
        SUM(revenue) AS gross_revenue
    FROM sales
    GROUP BY year_month
),

     monthly_returns AS (
         SELECT
             year_month,
             SUM(return_amount) AS return_value
         FROM returns
         GROUP BY year_month
     )

SELECT
    s.year_month,
    ROUND(s.gross_revenue, 2) AS gross_revenue,
    ROUND(
            COALESCE(r.return_value, 0),
            2
    ) AS return_value,
    ROUND(
            s.gross_revenue - COALESCE(r.return_value, 0),
            2
    ) AS estimated_net_sales,
    ROUND(
            COALESCE(r.return_value, 0) * 100.0
                / NULLIF(s.gross_revenue, 0),
            2
    ) AS return_value_pct
FROM monthly_sales s
         LEFT JOIN monthly_returns r
                   ON s.year_month = r.year_month
ORDER BY s.year_month;


-- 09. Shopping Activity by Day and Hour

SELECT
    day_of_week,
    hour,
    COUNT(DISTINCT invoice_no) AS orders,
    ROUND(SUM(revenue), 2) AS revenue
FROM sales
GROUP BY day_of_week, hour
ORDER BY orders DESC
    LIMIT 20;


-- 10. Customer Revenue Ranking

WITH customer_revenue AS (
    SELECT
        customer_id,
        SUM(revenue) AS total_revenue,
        COUNT(DISTINCT invoice_no) AS orders
    FROM customer_sales
    GROUP BY customer_id
)

SELECT
    customer_id,
    ROUND(total_revenue, 2) AS total_revenue,
    orders,
    DENSE_RANK() OVER (
        ORDER BY total_revenue DESC
    ) AS customer_rank
FROM customer_revenue
ORDER BY customer_rank
    LIMIT 20;


-- 11. Pareto Analysis of Product Revenue

WITH product_revenue AS (
    SELECT
        stock_code,
        MIN(description) AS display_name,
        SUM(revenue) AS revenue
    FROM sales
    WHERE is_merchandise = 1
    GROUP BY stock_code
),

     ranked_products AS (
         SELECT
             stock_code,
             display_name,
             revenue,
             SUM(revenue) OVER (
            ORDER BY revenue DESC, stock_code
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ) AS cumulative_revenue,
             SUM(revenue) OVER () AS total_revenue
         FROM product_revenue
     )

SELECT
    stock_code,
    display_name,
    ROUND(revenue, 2) AS revenue,
    ROUND(
            cumulative_revenue * 100.0 /
            NULLIF(total_revenue, 0),
            2
    ) AS cumulative_revenue_pct
FROM ranked_products
ORDER BY revenue DESC, stock_code;


-- 12. Revenue Concentration by Customer

WITH customer_revenue AS (
    SELECT
        customer_id,
        SUM(revenue) AS revenue
    FROM customer_sales
    GROUP BY customer_id
),

     customer_groups AS (
         SELECT
             customer_id,
             revenue,
             NTILE(10) OVER (
            ORDER BY revenue DESC, customer_id
        ) AS spending_decile
         FROM customer_revenue
     )

SELECT
    spending_decile,
    COUNT(*) AS customers,
    ROUND(SUM(revenue), 2) AS revenue,
    ROUND(
            SUM(revenue) * 100.0 /
            (SELECT SUM(revenue) FROM customer_revenue),
            2
    ) AS revenue_share_pct
FROM customer_groups
GROUP BY spending_decile
ORDER BY spending_decile;
