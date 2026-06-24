"""
02_sql_analysis.py
E-Commerce Sales & Customer Churn Analysis
Step 2: SQL Business Analysis (SQLite)
Author: Dinesh | GitHub: your-username
"""

import pandas as pd
import sqlite3
import os
import warnings
warnings.filterwarnings("ignore")

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC = os.path.join(BASE, "data", "processed")
DB   = os.path.join(PROC, "ecommerce.db")

print("=" * 60)
print("  E-COMMERCE ANALYSIS — STEP 2: SQL BUSINESS ANALYSIS")
print("=" * 60)

# ── Load clean data into SQLite ───────────────────────────────────────────────
print("\n[1] Loading clean data into SQLite database...")
df = pd.read_csv(os.path.join(PROC, "clean_sales.csv"), parse_dates=["InvoiceDate"])

conn = sqlite3.connect(DB)
df.to_sql("sales", conn, if_exists="replace", index=False)
print(f"    Table 'sales' created: {len(df):,} rows")

# ── Helper to run & print a query ────────────────────────────────────────────
def run_query(title, sql, limit=10):
    result = pd.read_sql_query(sql, conn)
    print(f"\n{'─'*60}")
    print(f"  Q: {title}")
    print(f"{'─'*60}")
    print(result.head(limit).to_string(index=False))
    return result

# ── Query 1: Total KPIs ───────────────────────────────────────────────────────
kpis = run_query(
    "Overall Business KPIs",
    """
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
    ) agg USING (InvoiceNo)
    """
)

# ── Query 2: Monthly Revenue Trend ───────────────────────────────────────────
monthly_rev = run_query(
    "Monthly Revenue Trend",
    """
    SELECT
        YearMonth,
        COUNT(DISTINCT InvoiceNo)        AS orders,
        ROUND(SUM(TotalPrice), 2)        AS revenue,
        ROUND(AVG(TotalPrice * Quantity / Quantity), 2) AS avg_item_price
    FROM sales
    GROUP BY YearMonth
    ORDER BY YearMonth
    """,
    limit=24
)

# ── Query 3: Revenue by Country ───────────────────────────────────────────────
country_rev = run_query(
    "Revenue by Country (Top 10)",
    """
    SELECT
        Country,
        COUNT(DISTINCT CustomerID)           AS customers,
        COUNT(DISTINCT InvoiceNo)            AS orders,
        ROUND(SUM(TotalPrice), 2)            AS revenue,
        ROUND(SUM(TotalPrice) * 100.0 /
              (SELECT SUM(TotalPrice) FROM sales), 2) AS pct_revenue
    FROM sales
    GROUP BY Country
    ORDER BY revenue DESC
    LIMIT 10
    """
)

# ── Query 4: Top 10 Products by Revenue ──────────────────────────────────────
top_products = run_query(
    "Top 10 Products by Revenue",
    """
    SELECT
        StockCode,
        Description,
        Category,
        SUM(Quantity)                        AS total_qty_sold,
        ROUND(SUM(TotalPrice), 2)            AS total_revenue,
        ROUND(AVG(UnitPrice), 2)             AS avg_unit_price
    FROM sales
    GROUP BY StockCode, Description, Category
    ORDER BY total_revenue DESC
    LIMIT 10
    """
)

# ── Query 5: Revenue by Category ─────────────────────────────────────────────
cat_rev = run_query(
    "Revenue & Orders by Product Category",
    """
    SELECT
        Category,
        COUNT(DISTINCT InvoiceNo)            AS orders,
        ROUND(SUM(TotalPrice), 2)            AS revenue,
        ROUND(AVG(UnitPrice), 2)             AS avg_price,
        ROUND(SUM(TotalPrice) * 100.0 /
              (SELECT SUM(TotalPrice) FROM sales), 2) AS pct_revenue
    FROM sales
    GROUP BY Category
    ORDER BY revenue DESC
    """
)

# ── Query 6: Quarterly Revenue & Growth ──────────────────────────────────────
quarterly = run_query(
    "Quarterly Revenue with YoY Growth",
    """
    WITH q AS (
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
        LAG(revenue) OVER (ORDER BY Quarter) AS prev_quarter_revenue,
        ROUND(
            (revenue - LAG(revenue) OVER (ORDER BY Quarter)) * 100.0 /
            LAG(revenue) OVER (ORDER BY Quarter), 1
        ) AS qoq_growth_pct
    FROM q
    ORDER BY Quarter
    """,
    limit=12
)

# ── Query 7: Repeat vs One-time Customers ────────────────────────────────────
repeat = run_query(
    "Repeat vs One-Time Customer Split",
    """
    WITH customer_orders AS (
        SELECT CustomerID, COUNT(DISTINCT InvoiceNo) AS order_count
        FROM sales GROUP BY CustomerID
    )
    SELECT
        CASE WHEN order_count = 1 THEN 'One-time' ELSE 'Repeat' END AS customer_type,
        COUNT(*) AS customers,
        ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM customer_orders), 1) AS pct
    FROM customer_orders
    GROUP BY customer_type
    """
)

# ── Query 8: Average Order Value by Country ───────────────────────────────────
aov_country = run_query(
    "Average Order Value by Country",
    """
    WITH order_totals AS (
        SELECT InvoiceNo, Country, SUM(TotalPrice) AS order_total
        FROM sales GROUP BY InvoiceNo, Country
    )
    SELECT
        Country,
        COUNT(InvoiceNo)             AS orders,
        ROUND(AVG(order_total), 2)   AS avg_order_value,
        ROUND(MIN(order_total), 2)   AS min_order,
        ROUND(MAX(order_total), 2)   AS max_order
    FROM order_totals
    GROUP BY Country
    ORDER BY avg_order_value DESC
    LIMIT 10
    """
)

# ── Query 9: Top customers by revenue (Pareto) ────────────────────────────────
top_customers = run_query(
    "Top 10 Customers by Lifetime Value",
    """
    SELECT
        CustomerID,
        Country,
        COUNT(DISTINCT InvoiceNo)    AS total_orders,
        ROUND(SUM(TotalPrice), 2)    AS lifetime_value,
        ROUND(AVG(TotalPrice), 2)    AS avg_transaction_value,
        MIN(DATE(InvoiceDate))       AS first_purchase,
        MAX(DATE(InvoiceDate))       AS last_purchase
    FROM sales
    GROUP BY CustomerID, Country
    ORDER BY lifetime_value DESC
    LIMIT 10
    """
)

# ── Query 10: Revenue by Day of Week ─────────────────────────────────────────
dow_rev = run_query(
    "Revenue and Orders by Day of Week",
    """
    SELECT
        DayOfWeek,
        COUNT(DISTINCT InvoiceNo)    AS orders,
        ROUND(SUM(TotalPrice), 2)    AS revenue,
        ROUND(AVG(TotalPrice), 2)    AS avg_item_revenue
    FROM sales
    GROUP BY DayOfWeek
    ORDER BY orders DESC
    """
)

# ── Query 11: Window Function — Running Revenue ───────────────────────────────
running_rev = run_query(
    "Running Total Revenue by Month (Window Function)",
    """
    WITH monthly AS (
        SELECT YearMonth, ROUND(SUM(TotalPrice), 2) AS monthly_revenue
        FROM sales GROUP BY YearMonth
    )
    SELECT
        YearMonth,
        monthly_revenue,
        ROUND(SUM(monthly_revenue) OVER (ORDER BY YearMonth), 2) AS running_total,
        ROUND(AVG(monthly_revenue) OVER (
            ORDER BY YearMonth ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ), 2) AS rolling_3m_avg
    FROM monthly
    ORDER BY YearMonth
    """,
    limit=24
)

# ── Query 12: Return Rate by Category ────────────────────────────────────────
returns_df = pd.read_csv(os.path.join(PROC, "returns.csv"))
returns_df.to_sql("returns", conn, if_exists="replace", index=False)

return_rate = run_query(
    "Return Rate by Product Category",
    """
    SELECT
        s.Category,
        COUNT(DISTINCT s.InvoiceNo)                           AS sales_invoices,
        COUNT(DISTINCT r.InvoiceNo)                           AS return_invoices,
        ROUND(COUNT(DISTINCT r.InvoiceNo) * 100.0 /
              COUNT(DISTINCT s.InvoiceNo), 1)                 AS return_rate_pct
    FROM sales s
    LEFT JOIN returns r ON s.Category = r.Category
    GROUP BY s.Category
    ORDER BY return_rate_pct DESC
    """
)

# ── Save all results ──────────────────────────────────────────────────────────
print(f"\n{'─'*60}")
print("[*] Saving all query results...")

output_path = os.path.join(PROC, "sql_results.xlsx")
with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
    kpis.to_excel(writer,          sheet_name="KPIs",            index=False)
    monthly_rev.to_excel(writer,   sheet_name="Monthly_Revenue", index=False)
    country_rev.to_excel(writer,   sheet_name="Country_Revenue", index=False)
    top_products.to_excel(writer,  sheet_name="Top_Products",    index=False)
    cat_rev.to_excel(writer,       sheet_name="Category_Revenue",index=False)
    quarterly.to_excel(writer,     sheet_name="Quarterly_Growth",index=False)
    repeat.to_excel(writer,        sheet_name="Customer_Types",  index=False)
    aov_country.to_excel(writer,   sheet_name="AOV_by_Country",  index=False)
    top_customers.to_excel(writer, sheet_name="Top_Customers",   index=False)
    dow_rev.to_excel(writer,       sheet_name="DOW_Revenue",     index=False)
    running_rev.to_excel(writer,   sheet_name="Running_Revenue", index=False)
    return_rate.to_excel(writer,   sheet_name="Return_Rates",    index=False)

print(f"    Saved: sql_results.xlsx (12 sheets)")

conn.close()
print("\n✓ Step 2 complete. Run 03_rfm_analysis.py next.\n")
