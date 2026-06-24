# E-Commerce Sales & Customer Churn Analysis

**Tools:** Python · SQL (SQLite) · Pandas · Matplotlib · Seaborn · Power BI / Tableau  
**Domain:** Retail Analytics · Customer Intelligence · Business Strategy

---

## Business Problem

An online UK-based retailer generates thousands of transactions daily but has no structured way to answer critical questions: *Who are our most valuable customers? Which ones are about to leave? What drives revenue?*

This project performs a full analytical deep-dive on 2 years of transactional data to answer those questions — producing actionable recommendations around customer retention, product strategy, and geographic expansion.

---

## Key Findings

| Insight | Finding |
|---|---|
| Revenue concentration | Top **23.8%** of customers generate **80%** of revenue (Pareto) |
| Customer churn | **74.8%** of customers inactive for 90+ days — significant retention opportunity |
| Repeat purchase | **47.4%** of customers made more than 1 order |
| Top segment | "Champions" (22% of customers) contribute **73%** of total revenue |
| Best category | Kitchen products drive **34%** of all revenue |
| Highest AOV country | Spain and Switzerland show **17% higher** average order value than UK |
| Seasonality | Q1 and Q2 consistently outperform Q3 and Q4 |

---

## Project Structure

```
ecommerce-analysis/
│
├── data/
│   ├── raw/                        # Source dataset (generated)
│   │   └── online_retail.csv
│   ├── processed/                  # All outputs
│   │   ├── clean_sales.csv         # Cleaned transactions
│   │   ├── rfm_segments.csv        # Customer segments
│   │   ├── sql_results.xlsx        # All 12 SQL query results
│   │   └── ecommerce.db            # SQLite database
│   └── generate_dataset.py         # Dataset generator
│
├── notebooks/
│   ├── 01_data_cleaning.py         # Data quality & EDA
│   ├── 02_sql_analysis.py          # 12 business SQL queries
│   ├── 03_rfm_churn_analysis.py    # RFM segmentation + churn
│   └── 04_dashboard_charts.py      # Publication-ready visuals
│
├── sql/
│   └── business_queries.sql        # All SQL queries (standalone)
│
├── dashboard/
│   └── screenshots/                # 9 chart PNG exports
│
├── run_all.py                      # One-command pipeline runner
├── requirements.txt
└── README.md
```

---

## Methodology

### 1. Data Cleaning
- Removed 1,662 guest transactions (missing CustomerID)
- Separated 2,707 returns from 51,031 sales transactions
- Engineered features: TotalPrice, YearMonth, Quarter, DayOfWeek
- Validated data types and date ranges

### 2. SQL Analysis (12 Queries)
Business questions answered using SQL with CTEs and window functions:

| # | Query | Business Value |
|---|---|---|
| Q1 | Overall KPIs | Executive scorecard |
| Q2 | Monthly revenue trend | Seasonality detection |
| Q3 | Revenue by country | Geographic strategy |
| Q4 | Top 10 products | Inventory prioritisation |
| Q5 | Revenue by category | Portfolio management |
| Q6 | QoQ growth (LAG) | Business momentum |
| Q7 | Repeat vs one-time customers | Loyalty analysis |
| Q8 | AOV by country | Market quality |
| Q9 | Top customers by CLV | VIP identification |
| Q10 | Day-of-week patterns | Campaign timing |
| Q11 | Running total + rolling avg | Growth trajectory |
| Q12 | Churn identification | Retention targeting |

### 3. RFM Customer Segmentation
Customers scored on **Recency, Frequency, Monetary** (1–5 quintile scale) and assigned to 9 segments:

| Segment | Customers | Avg Revenue | Strategy |
|---|---|---|---|
| Champions | 979 | £455.79 | Reward & upsell |
| Loyal Customers | 671 | £98.75 | Nurture |
| At Risk | 661 | £46.97 | Win-back campaign |
| Cannot Lose Them | 277 | £64.43 | Urgent re-engagement |
| Potential Loyalists | 407 | £12.65 | Push second purchase |
| Lost | 189 | £11.04 | Low-cost reactivation |

### 4. Churn Analysis
- **Definition:** Customer inactive for ≥90 days
- **Overall churn rate:** 74.8%
- **Revenue at risk:** £204,267 (33.7% of total)
- **At Risk + Cannot Lose Them segments** account for highest revenue exposure

---

## Dashboard Charts

| Chart | Description |
|---|---|
| `00_full_dashboard.png` | Full portfolio-ready combined dashboard |
| `01_eda_overview.png` | EDA: Revenue, countries, categories, DOW |
| `02_rfm_churn.png` | RFM scatter, segment counts, churn pie |
| `03_pareto.png` | Customer revenue concentration curve |
| `04_kpi_cards.png` | Executive KPI summary cards |
| `05_monthly_revenue.png` | Monthly trend with rolling average |
| `06_segment_bubble.png` | Recency vs Frequency bubble chart |
| `07_quarterly_waterfall.png` | QoQ revenue waterfall |
| `08_cohort_heatmap.png` | Customer retention cohort heatmap |

---

## How to Run

```bash
# 1. Clone the repo
git clone https://github.com/your-username/ecommerce-analysis.git
cd ecommerce-analysis

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the full pipeline (one command)
python run_all.py
```

All outputs will be saved to `data/processed/` and `dashboard/screenshots/`.

---

## Business Recommendations

1. **Retention programme for "At Risk" segment** — 661 customers who used to buy regularly show declining recency. A targeted email campaign could recover an estimated £31K in revenue.

2. **Double down on Kitchen and Home Decor** — these two categories alone account for 50% of revenue with strong repeat purchase rates.

3. **International expansion: Spain & Switzerland** — both markets show 17% higher AOV than the UK average despite smaller customer bases, suggesting higher purchasing power.

4. **Push second purchase for Potential Loyalists** — 407 customers who bought once at low value. A coupon-triggered second purchase has a 3x LTV multiplier in retail.

5. **Seasonal inventory planning** — Q1 and Q2 consistently outperform Q3/Q4. Pre-loading inventory by December prevents stockout losses.

---

## Skills Demonstrated

- **Python:** Pandas, Matplotlib, Seaborn, NumPy, data pipeline design
- **SQL:** CTEs, window functions (LAG, SUM OVER, AVG OVER), CASE WHEN, date arithmetic
- **Analytics:** RFM segmentation, cohort analysis, churn analysis, Pareto analysis
- **Visualisation:** Multi-panel dashboards, heatmaps, waterfall charts, bubble charts
- **Business thinking:** Translating data into actionable recommendations

---

## Author

**Dinesh**  
B.Tech Computer Science | Data Analytics & AI  
Hyderabad, India  

[LinkedIn](https://linkedin.com/in/your-profile) · [GitHub](https://github.com/your-username)
