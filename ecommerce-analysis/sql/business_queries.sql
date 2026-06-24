-- ============================================================
-- E-Commerce Sales & Customer Churn Analysis
-- Business SQL Queries (SQLite / PostgreSQL compatible)
-- Author: Dinesh | GitHub: your-username
-- ============================================================

-- ── SETUP: Load CSV into SQLite ──────────────────────────────────────────────
-- Run from terminal:
--   sqlite3 ecommerce.db
--   .mode csv
--   .import data/processed/clean_sales.csv sales
-- ────────────────────────────────────────────────────────────────────────────


-- ────────────────────────────────────────────────────────────────────────────
-- Q1: OVERALL BUSINESS KPIs
-- Purpose: Executive summary — single-row scorecard
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    COUNT(DISTINCT CustomerID)              AS total_customers,
    COUNT(DISTINCT InvoiceNo)               AS total_orders,
    COUNT(DISTINCT StockCode)               AS unique_products,
    ROUND(SUM(TotalPrice), 2)               AS total_revenue,
    ROUND(AVG(order_total), 2)              AS avg_order_value
FROM sales
JOIN (
    SELECT InvoiceNo, SUM(TotalPrice) AS order_total
    FROM sales GROUP BY InvoiceNo
) order_agg USING (InvoiceNo);


-- ────────────────────────────────────────────────────────────────────────────
-- Q2: MONTHLY REVENUE TREND
-- Purpose: Identify seasonality, growth/decline months
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    YearMonth,
    COUNT(DISTINCT InvoiceNo)        AS orders,
    COUNT(DISTINCT CustomerID)       AS active_customers,
    ROUND(SUM(TotalPrice), 2)        AS revenue,
    ROUND(SUM(TotalPrice) /
          COUNT(DISTINCT InvoiceNo), 2) AS avg_order_value
FROM sales
GROUP BY YearMonth
ORDER BY YearMonth;


-- ────────────────────────────────────────────────────────────────────────────
-- Q3: REVENUE BY COUNTRY WITH % SHARE
-- Purpose: Geographic analysis — where is the money coming from?
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Country,
    COUNT(DISTINCT CustomerID)           AS customers,
    COUNT(DISTINCT InvoiceNo)            AS orders,
    ROUND(SUM(TotalPrice), 2)            AS revenue,
    ROUND(SUM(TotalPrice) * 100.0 /
          (SELECT SUM(TotalPrice) FROM sales), 2) AS pct_of_total_revenue
FROM sales
GROUP BY Country
ORDER BY revenue DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- Q4: TOP 10 PRODUCTS BY REVENUE
-- Purpose: Identify bestsellers — inform stock and marketing decisions
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    StockCode,
    Description,
    Category,
    SUM(Quantity)                        AS units_sold,
    ROUND(SUM(TotalPrice), 2)            AS total_revenue,
    ROUND(AVG(UnitPrice), 2)             AS avg_unit_price,
    COUNT(DISTINCT CustomerID)           AS unique_buyers
FROM sales
GROUP BY StockCode, Description, Category
ORDER BY total_revenue DESC
LIMIT 10;


-- ────────────────────────────────────────────────────────────────────────────
-- Q5: REVENUE BY PRODUCT CATEGORY
-- Purpose: Which categories drive the business?
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    Category,
    COUNT(DISTINCT InvoiceNo)            AS orders,
    SUM(Quantity)                        AS total_units_sold,
    ROUND(SUM(TotalPrice), 2)            AS revenue,
    ROUND(AVG(UnitPrice), 2)             AS avg_price,
    ROUND(SUM(TotalPrice) * 100.0 /
          (SELECT SUM(TotalPrice) FROM sales), 2) AS pct_revenue
FROM sales
GROUP BY Category
ORDER BY revenue DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- Q6: QUARTERLY REVENUE WITH QoQ GROWTH (WINDOW FUNCTION)
-- Purpose: Measure business momentum quarter-over-quarter
-- Skills: CTE + LAG window function
-- ────────────────────────────────────────────────────────────────────────────
WITH quarterly_rev AS (
    SELECT
        Quarter,
        Year,
        ROUND(SUM(TotalPrice), 2) AS revenue
    FROM sales
    GROUP BY Quarter, Year
)
SELECT
    Quarter,
    revenue,
    LAG(revenue) OVER (ORDER BY Quarter)    AS prev_quarter_revenue,
    ROUND(
        (revenue - LAG(revenue) OVER (ORDER BY Quarter)) * 100.0 /
        LAG(revenue) OVER (ORDER BY Quarter),
        1
    )                                        AS qoq_growth_pct
FROM quarterly_rev
ORDER BY Quarter;


-- ────────────────────────────────────────────────────────────────────────────
-- Q7: REPEAT vs ONE-TIME CUSTOMERS
-- Purpose: Understand customer loyalty split
-- Skills: CTE + CASE WHEN
-- ────────────────────────────────────────────────────────────────────────────
WITH customer_purchase_count AS (
    SELECT
        CustomerID,
        COUNT(DISTINCT InvoiceNo) AS order_count
    FROM sales
    GROUP BY CustomerID
)
SELECT
    CASE
        WHEN order_count = 1  THEN 'One-time buyer'
        WHEN order_count <= 3 THEN 'Occasional buyer (2–3 orders)'
        WHEN order_count <= 7 THEN 'Regular buyer (4–7 orders)'
        ELSE                       'Loyal buyer (8+ orders)'
    END                                          AS customer_tier,
    COUNT(*)                                     AS customers,
    ROUND(COUNT(*) * 100.0 /
          (SELECT COUNT(*) FROM customer_purchase_count), 1) AS pct,
    ROUND(AVG(order_count), 1)                   AS avg_orders
FROM customer_purchase_count
GROUP BY customer_tier
ORDER BY avg_orders;


-- ────────────────────────────────────────────────────────────────────────────
-- Q8: AVERAGE ORDER VALUE (AOV) BY COUNTRY
-- Purpose: Find high-value markets for potential expansion
-- ────────────────────────────────────────────────────────────────────────────
WITH order_totals AS (
    SELECT
        InvoiceNo,
        Country,
        SUM(TotalPrice) AS order_total
    FROM sales
    GROUP BY InvoiceNo, Country
)
SELECT
    Country,
    COUNT(InvoiceNo)                     AS orders,
    ROUND(AVG(order_total), 2)           AS avg_order_value,
    ROUND(MIN(order_total), 2)           AS min_order,
    ROUND(MAX(order_total), 2)           AS max_order,
    ROUND(SUM(order_total), 2)           AS total_revenue
FROM order_totals
GROUP BY Country
ORDER BY avg_order_value DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- Q9: TOP CUSTOMERS BY LIFETIME VALUE (CLV)
-- Purpose: Identify VIP customers — who drives the most revenue?
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    CustomerID,
    Country,
    COUNT(DISTINCT InvoiceNo)            AS total_orders,
    ROUND(SUM(TotalPrice), 2)            AS lifetime_value,
    ROUND(AVG(TotalPrice), 2)            AS avg_transaction_value,
    MIN(DATE(InvoiceDate))               AS first_purchase_date,
    MAX(DATE(InvoiceDate))               AS last_purchase_date,
    ROUND(
        JULIANDAY(MAX(InvoiceDate)) -
        JULIANDAY(MIN(InvoiceDate))
    )                                    AS customer_lifespan_days
FROM sales
GROUP BY CustomerID, Country
ORDER BY lifetime_value DESC
LIMIT 20;


-- ────────────────────────────────────────────────────────────────────────────
-- Q10: DAY-OF-WEEK SALES PATTERN
-- Purpose: Optimise marketing campaigns and logistics by weekday
-- ────────────────────────────────────────────────────────────────────────────
SELECT
    DayOfWeek,
    COUNT(DISTINCT InvoiceNo)            AS orders,
    COUNT(DISTINCT CustomerID)           AS active_customers,
    ROUND(SUM(TotalPrice), 2)            AS revenue,
    ROUND(AVG(TotalPrice), 2)            AS avg_item_value
FROM sales
GROUP BY DayOfWeek
ORDER BY orders DESC;


-- ────────────────────────────────────────────────────────────────────────────
-- Q11: RUNNING REVENUE TOTAL WITH 3-MONTH ROLLING AVERAGE
-- Purpose: Visualise business growth trajectory
-- Skills: Window functions — SUM OVER, AVG OVER with ROWS BETWEEN
-- ────────────────────────────────────────────────────────────────────────────
WITH monthly_rev AS (
    SELECT
        YearMonth,
        ROUND(SUM(TotalPrice), 2) AS monthly_revenue
    FROM sales
    GROUP BY YearMonth
)
SELECT
    YearMonth,
    monthly_revenue,
    ROUND(SUM(monthly_revenue) OVER (
        ORDER BY YearMonth
    ), 2)                                        AS running_total,
    ROUND(AVG(monthly_revenue) OVER (
        ORDER BY YearMonth
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 2)                                        AS rolling_3m_avg,
    ROUND(monthly_revenue - LAG(monthly_revenue) OVER (
        ORDER BY YearMonth
    ), 2)                                        AS mom_change
FROM monthly_rev
ORDER BY YearMonth;


-- ────────────────────────────────────────────────────────────────────────────
-- Q12: CUSTOMER CHURN IDENTIFICATION (90-day rule)
-- Purpose: Flag at-risk customers before they're fully lost
-- Skills: JULIANDAY date arithmetic, CASE WHEN, subquery
-- ────────────────────────────────────────────────────────────────────────────
WITH last_purchase AS (
    SELECT
        CustomerID,
        Country,
        MAX(InvoiceDate)                         AS last_purchase_date,
        COUNT(DISTINCT InvoiceNo)               AS total_orders,
        ROUND(SUM(TotalPrice), 2)               AS total_revenue
    FROM sales
    GROUP BY CustomerID, Country
),
churn_flags AS (
    SELECT
        CustomerID,
        Country,
        last_purchase_date,
        total_orders,
        total_revenue,
        ROUND(JULIANDAY('2024-01-01') -
              JULIANDAY(last_purchase_date))     AS days_since_purchase,
        CASE
            WHEN JULIANDAY('2024-01-01') -
                 JULIANDAY(last_purchase_date) > 90
            THEN 'Churned'
            ELSE 'Active'
        END                                      AS churn_status
    FROM last_purchase
)
SELECT
    churn_status,
    COUNT(*)                                     AS customers,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM churn_flags), 1) AS pct,
    ROUND(AVG(total_orders), 1)                  AS avg_orders,
    ROUND(AVG(total_revenue), 2)                 AS avg_revenue,
    ROUND(SUM(total_revenue), 2)                 AS total_revenue_segment
FROM churn_flags
GROUP BY churn_status;
