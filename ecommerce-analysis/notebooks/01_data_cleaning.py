"""
01_data_cleaning.py
E-Commerce Sales & Customer Churn Analysis
Step 1: Data Cleaning & Exploratory Data Analysis
Author: Dinesh | GitHub: your-username
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os
import warnings
warnings.filterwarnings("ignore")

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW   = os.path.join(BASE, "data", "raw", "online_retail.csv")
PROC  = os.path.join(BASE, "data", "processed")
PLOTS = os.path.join(BASE, "dashboard", "screenshots")
os.makedirs(PROC,  exist_ok=True)
os.makedirs(PLOTS, exist_ok=True)

PALETTE = ["#2563EB", "#16A34A", "#D97706", "#DC2626", "#7C3AED", "#0891B2"]
sns.set_theme(style="whitegrid", palette=PALETTE, font_scale=1.05)
plt.rcParams.update({"figure.dpi": 150, "savefig.bbox": "tight", "savefig.facecolor": "white"})

print("=" * 60)
print("  E-COMMERCE ANALYSIS — STEP 1: DATA CLEANING & EDA")
print("=" * 60)

# ── 1. Load raw data ──────────────────────────────────────────────────────────
print("\n[1] Loading raw dataset...")
df = pd.read_csv(RAW, parse_dates=["InvoiceDate"])
print(f"    Rows: {len(df):,}  |  Columns: {df.shape[1]}")
print(f"    Memory: {df.memory_usage(deep=True).sum() / 1e6:.1f} MB")

# ── 2. Initial quality check ──────────────────────────────────────────────────
print("\n[2] Missing values per column:")
missing = df.isnull().sum()
for col, cnt in missing[missing > 0].items():
    print(f"    {col:<20} {cnt:>6,} ({cnt/len(df)*100:.1f}%)")

print(f"\n    Duplicate rows: {df.duplicated().sum():,}")
print(f"    Date range    : {df['InvoiceDate'].min().date()} → {df['InvoiceDate'].max().date()}")

# ── 3. Clean: drop guest orders (no CustomerID) ───────────────────────────────
print("\n[3] Removing guest orders (missing CustomerID)...")
before = len(df)
df = df.dropna(subset=["CustomerID"])
print(f"    Dropped: {before - len(df):,} rows  |  Remaining: {len(df):,}")

# ── 4. Clean: separate returns from sales ────────────────────────────────────
print("\n[4] Separating returns (Quantity < 0 or Invoice starts with 'C')...")
returns = df[df["Quantity"] < 0].copy()
df_sales = df[df["Quantity"] > 0].copy()
print(f"    Returns : {len(returns):,} rows")
print(f"    Sales   : {len(df_sales):,} rows")

# ── 5. Clean: remove zero/negative prices ────────────────────────────────────
print("\n[5] Removing rows with UnitPrice <= 0...")
before = len(df_sales)
df_sales = df_sales[df_sales["UnitPrice"] > 0]
print(f"    Dropped: {before - len(df_sales):,}  |  Remaining: {len(df_sales):,}")

# ── 6. Feature engineering ────────────────────────────────────────────────────
print("\n[6] Engineering features...")
df_sales["TotalPrice"]  = (df_sales["Quantity"] * df_sales["UnitPrice"]).round(2)
df_sales["Year"]        = df_sales["InvoiceDate"].dt.year
df_sales["Month"]       = df_sales["InvoiceDate"].dt.month
df_sales["MonthName"]   = df_sales["InvoiceDate"].dt.strftime("%b")
df_sales["Quarter"]     = df_sales["InvoiceDate"].dt.to_period("Q").astype(str)
df_sales["DayOfWeek"]   = df_sales["InvoiceDate"].dt.day_name()
df_sales["YearMonth"]   = df_sales["InvoiceDate"].dt.to_period("M").astype(str)
df_sales["CustomerID"]  = df_sales["CustomerID"].astype(str)

print(f"    TotalPrice range: £{df_sales['TotalPrice'].min():.2f} – £{df_sales['TotalPrice'].max():.2f}")
print(f"    Unique customers: {df_sales['CustomerID'].nunique():,}")
print(f"    Unique products : {df_sales['StockCode'].nunique():,}")
print(f"    Total revenue   : £{df_sales['TotalPrice'].sum():,.2f}")

# ── 7. Save clean data ────────────────────────────────────────────────────────
clean_path   = os.path.join(PROC, "clean_sales.csv")
returns_path = os.path.join(PROC, "returns.csv")
df_sales.to_csv(clean_path, index=False)
returns.to_csv(returns_path, index=False)
print(f"\n[7] Saved clean_sales.csv ({len(df_sales):,} rows) and returns.csv ({len(returns):,} rows)")

# ── 8. EDA Plots ──────────────────────────────────────────────────────────────
print("\n[8] Generating EDA plots...")

# Plot 1 — Monthly Revenue Trend
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("E-Commerce: Exploratory Data Analysis", fontsize=16, fontweight="bold", y=1.01)

monthly = df_sales.groupby("YearMonth")["TotalPrice"].sum().reset_index()
monthly.columns = ["YearMonth", "Revenue"]
ax = axes[0, 0]
ax.bar(range(len(monthly)), monthly["Revenue"] / 1000, color=PALETTE[0], alpha=0.85, width=0.7)
ax.set_xticks(range(len(monthly)))
ax.set_xticklabels(monthly["YearMonth"], rotation=45, ha="right", fontsize=7)
ax.set_title("Monthly Revenue Trend (£000s)", fontweight="bold")
ax.set_ylabel("Revenue (£000s)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.0f}K"))

# Plot 2 — Revenue by Country
top_countries = df_sales.groupby("Country")["TotalPrice"].sum().sort_values(ascending=False).head(8)
ax = axes[0, 1]
bars = ax.barh(top_countries.index[::-1], top_countries.values[::-1] / 1000, color=PALETTE[1], alpha=0.85)
ax.set_title("Revenue by Country (Top 8, £000s)", fontweight="bold")
ax.set_xlabel("Revenue (£000s)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.0f}K"))

# Plot 3 — Revenue by Category
cat_rev = df_sales.groupby("Category")["TotalPrice"].sum().sort_values(ascending=False)
ax = axes[1, 0]
colors = PALETTE[:len(cat_rev)]
ax.bar(cat_rev.index, cat_rev.values / 1000, color=colors, alpha=0.85)
ax.set_xticklabels(cat_rev.index, rotation=30, ha="right", fontsize=8)
ax.set_title("Revenue by Product Category (£000s)", fontweight="bold")
ax.set_ylabel("Revenue (£000s)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.0f}K"))

# Plot 4 — Orders by Day of Week
dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
dow = df_sales.groupby("DayOfWeek")["InvoiceNo"].nunique().reindex(dow_order)
ax = axes[1, 1]
ax.bar(dow.index, dow.values, color=PALETTE[3], alpha=0.85)
ax.set_xticklabels(dow.index, rotation=30, ha="right", fontsize=8)
ax.set_title("Number of Orders by Day of Week", fontweight="bold")
ax.set_ylabel("Number of Orders")

plt.tight_layout()
plt.savefig(os.path.join(PLOTS, "01_eda_overview.png"))
plt.close()
print(f"    Saved: 01_eda_overview.png")

# ── 9. Summary statistics ─────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("  CLEANING SUMMARY")
print("=" * 60)
summary = {
    "Total clean sales rows"    : f"{len(df_sales):,}",
    "Unique customers"          : f"{df_sales['CustomerID'].nunique():,}",
    "Unique invoices"           : f"{df_sales['InvoiceNo'].nunique():,}",
    "Unique products"           : f"{df_sales['StockCode'].nunique():,}",
    "Total revenue"             : f"£{df_sales['TotalPrice'].sum():,.2f}",
    "Average order value (AOV)" : f"£{df_sales.groupby('InvoiceNo')['TotalPrice'].sum().mean():.2f}",
    "Date range"                : f"{df_sales['InvoiceDate'].min().date()} → {df_sales['InvoiceDate'].max().date()}",
    "Countries"                 : f"{df_sales['Country'].nunique()}",
    "Return transactions"       : f"{len(returns):,}",
}
for k, v in summary.items():
    print(f"  {k:<35} {v}")

print("\n✓ Step 1 complete. Run 02_sql_analysis.py next.\n")
