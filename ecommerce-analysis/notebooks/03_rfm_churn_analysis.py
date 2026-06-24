"""
03_rfm_churn_analysis.py
E-Commerce Sales & Customer Churn Analysis
Step 3: RFM Segmentation + Churn Analysis
Author: Dinesh | GitHub: your-username
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mticker
import seaborn as sns
import os
import warnings
warnings.filterwarnings("ignore")

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC  = os.path.join(BASE, "data", "processed")
PLOTS = os.path.join(BASE, "dashboard", "screenshots")

PALETTE = ["#2563EB", "#16A34A", "#D97706", "#DC2626", "#7C3AED", "#0891B2"]
sns.set_theme(style="whitegrid", palette=PALETTE, font_scale=1.05)
plt.rcParams.update({"figure.dpi": 150, "savefig.bbox": "tight", "savefig.facecolor": "white"})

print("=" * 60)
print("  E-COMMERCE ANALYSIS — STEP 3: RFM & CHURN ANALYSIS")
print("=" * 60)

# ── Load clean data ───────────────────────────────────────────────────────────
df = pd.read_csv(os.path.join(PROC, "clean_sales.csv"), parse_dates=["InvoiceDate"])
df["CustomerID"] = df["CustomerID"].astype(str)

# Reference date = 1 day after last transaction
SNAPSHOT_DATE = df["InvoiceDate"].max() + pd.Timedelta(days=1)
print(f"\n[1] Snapshot date for RFM: {SNAPSHOT_DATE.date()}")

# ── RFM CALCULATION ───────────────────────────────────────────────────────────
print("\n[2] Calculating RFM metrics per customer...")

rfm = df.groupby("CustomerID").agg(
    recency    = ("InvoiceDate",  lambda x: (SNAPSHOT_DATE - x.max()).days),
    frequency  = ("InvoiceNo",    "nunique"),
    monetary   = ("TotalPrice",   "sum"),
    first_date = ("InvoiceDate",  "min"),
    last_date  = ("InvoiceDate",  "max"),
    country    = ("Country",      "first"),
).reset_index()

rfm["monetary"] = rfm["monetary"].round(2)
rfm["customer_lifespan_days"] = (rfm["last_date"] - rfm["first_date"]).dt.days

print(f"    Customers analysed: {len(rfm):,}")
print(f"    Avg Recency   : {rfm['recency'].mean():.0f} days")
print(f"    Avg Frequency : {rfm['frequency'].mean():.1f} orders")
print(f"    Avg Monetary  : £{rfm['monetary'].mean():.2f}")

# ── RFM SCORING (1-5 quintiles) ───────────────────────────────────────────────
print("\n[3] Scoring R, F, M on 1–5 scale...")

# Recency: lower = better → reverse
rfm["R_score"] = pd.qcut(rfm["recency"],   q=5, labels=[5,4,3,2,1]).astype(int)
rfm["F_score"] = pd.qcut(rfm["frequency"].rank(method="first"), q=5, labels=[1,2,3,4,5]).astype(int)
rfm["M_score"] = pd.qcut(rfm["monetary"].rank(method="first"),  q=5, labels=[1,2,3,4,5]).astype(int)

rfm["RFM_score"]  = rfm["R_score"].astype(str) + rfm["F_score"].astype(str) + rfm["M_score"].astype(str)
rfm["RFM_total"]  = rfm["R_score"] + rfm["F_score"] + rfm["M_score"]

# ── CUSTOMER SEGMENTATION ─────────────────────────────────────────────────────
print("\n[4] Assigning customer segments...")

def segment_customer(row):
    r, f, m = row["R_score"], row["F_score"], row["M_score"]
    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    elif r >= 3 and f >= 3 and m >= 3:
        return "Loyal Customers"
    elif r >= 4 and f <= 2:
        return "Recent Customers"
    elif r >= 3 and f >= 2 and m <= 2:
        return "Potential Loyalists"
    elif r == 2 and f >= 2:
        return "At Risk"
    elif r <= 2 and f <= 2 and m >= 3:
        return "Cannot Lose Them"
    elif r <= 2 and f >= 3:
        return "Hibernating"
    elif r == 1 and f == 1 and m <= 2:
        return "Lost"
    else:
        return "Needs Attention"

rfm["Segment"] = rfm.apply(segment_customer, axis=1)

seg_summary = rfm.groupby("Segment").agg(
    customers  = ("CustomerID", "count"),
    avg_revenue= ("monetary",   "mean"),
    avg_orders = ("frequency",  "mean"),
    avg_recency= ("recency",    "mean"),
    total_rev  = ("monetary",   "sum"),
).round(2).sort_values("total_rev", ascending=False)

print(f"\n  {'Segment':<22} {'Customers':>10} {'Avg Revenue':>12} {'Avg Orders':>11} {'Total Rev':>12}")
print("  " + "─" * 70)
for seg, row in seg_summary.iterrows():
    print(f"  {seg:<22} {int(row.customers):>10,} £{row.avg_revenue:>10.2f} {row.avg_orders:>11.1f} £{row.total_rev:>10,.2f}")

# ── CHURN ANALYSIS ────────────────────────────────────────────────────────────
print("\n[5] Churn analysis (90-day inactivity = churned)...")

CHURN_THRESHOLD = 90

rfm["churned"] = rfm["recency"] > CHURN_THRESHOLD
churn_rate = rfm["churned"].mean() * 100

print(f"    Churn threshold : {CHURN_THRESHOLD} days of inactivity")
print(f"    Churned customers: {rfm['churned'].sum():,} / {len(rfm):,} ({churn_rate:.1f}%)")
print(f"    Active customers : {(~rfm['churned']).sum():,} ({100-churn_rate:.1f}%)")

# Revenue at risk from churned customers
churned_rev  = rfm[rfm["churned"]]["monetary"].sum()
active_rev   = rfm[~rfm["churned"]]["monetary"].sum()
print(f"\n    Revenue from churned customers  : £{churned_rev:,.2f}")
print(f"    Revenue from active  customers  : £{active_rev:,.2f}")
print(f"    Revenue at risk (churn)         : {churned_rev/(churned_rev+active_rev)*100:.1f}% of total")

# Churn by segment
churn_by_seg = rfm.groupby("Segment")["churned"].agg(["sum","count","mean"]).reset_index()
churn_by_seg.columns = ["Segment","churned","total","churn_rate"]
churn_by_seg["churn_rate"] = (churn_by_seg["churn_rate"]*100).round(1)
churn_by_seg = churn_by_seg.sort_values("churn_rate", ascending=False)

print(f"\n  Churn rate by segment:")
for _, row in churn_by_seg.iterrows():
    bar = "█" * int(row["churn_rate"] / 5)
    print(f"  {row['Segment']:<22} {bar:<20} {row['churn_rate']:.1f}%")

# ── SAVE RFM TABLE ────────────────────────────────────────────────────────────
rfm_out = os.path.join(PROC, "rfm_segments.csv")
rfm.to_csv(rfm_out, index=False)
print(f"\n[6] Saved rfm_segments.csv")

seg_summary_out = os.path.join(PROC, "segment_summary.csv")
seg_summary.reset_index().to_csv(seg_summary_out, index=False)

# ── PLOTS ─────────────────────────────────────────────────────────────────────
print("\n[7] Generating RFM & churn plots...")

fig, axes = plt.subplots(2, 3, figsize=(18, 11))
fig.suptitle("RFM Segmentation & Churn Analysis", fontsize=16, fontweight="bold")

seg_colors = {
    "Champions":          "#2563EB",
    "Loyal Customers":    "#16A34A",
    "Potential Loyalists":"#0891B2",
    "Recent Customers":   "#7C3AED",
    "Needs Attention":    "#D97706",
    "At Risk":            "#EA580C",
    "Cannot Lose Them":   "#DC2626",
    "Hibernating":        "#94A3B8",
    "Lost":               "#64748B",
}

# Plot 1 — Customer count by segment
seg_count = rfm["Segment"].value_counts()
colors_seg = [seg_colors.get(s, "#94A3B8") for s in seg_count.index]
axes[0,0].barh(seg_count.index[::-1], seg_count.values[::-1], color=colors_seg[::-1], alpha=0.9)
axes[0,0].set_title("Customers per Segment", fontweight="bold")
axes[0,0].set_xlabel("Number of Customers")

# Plot 2 — Revenue by segment
seg_rev = seg_summary["total_rev"].reset_index()
colors_rev = [seg_colors.get(s, "#94A3B8") for s in seg_rev["Segment"]]
axes[0,1].bar(range(len(seg_rev)), seg_rev["total_rev"] / 1000, color=colors_rev, alpha=0.9)
axes[0,1].set_xticks(range(len(seg_rev)))
axes[0,1].set_xticklabels(seg_rev["Segment"], rotation=30, ha="right", fontsize=7)
axes[0,1].set_title("Total Revenue by Segment (£000s)", fontweight="bold")
axes[0,1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.0f}K"))

# Plot 3 — Churn vs Active (pie)
labels  = ["Active", "Churned"]
sizes   = [(~rfm["churned"]).sum(), rfm["churned"].sum()]
explode = [0, 0.05]
axes[0,2].pie(sizes, labels=labels, autopct="%1.1f%%", explode=explode,
              colors=["#16A34A", "#DC2626"], startangle=140,
              textprops={"fontsize": 11})
axes[0,2].set_title(f"Churn Rate (90-day threshold)", fontweight="bold")

# Plot 4 — Recency distribution
axes[1,0].hist(rfm["recency"], bins=40, color=PALETTE[0], alpha=0.8, edgecolor="white")
axes[1,0].axvline(CHURN_THRESHOLD, color="#DC2626", linestyle="--", linewidth=1.5,
                   label=f"Churn threshold ({CHURN_THRESHOLD}d)")
axes[1,0].set_title("Recency Distribution (days since last purchase)", fontweight="bold")
axes[1,0].set_xlabel("Recency (days)")
axes[1,0].set_ylabel("Customers")
axes[1,0].legend()

# Plot 5 — RFM scatter: Frequency vs Monetary, coloured by Segment
for seg, grp in rfm.groupby("Segment"):
    axes[1,1].scatter(grp["frequency"], grp["monetary"], s=20,
                      label=seg, alpha=0.6,
                      color=seg_colors.get(seg, "#94A3B8"))
axes[1,1].set_title("Frequency vs Monetary by Segment", fontweight="bold")
axes[1,1].set_xlabel("Frequency (orders)")
axes[1,1].set_ylabel("Monetary (£)")
axes[1,1].legend(loc="upper right", fontsize=6, markerscale=1.5)

# Plot 6 — Churn rate by segment (horizontal bar)
churn_plot = churn_by_seg.sort_values("churn_rate")
bar_colors = [seg_colors.get(s, "#94A3B8") for s in churn_plot["Segment"]]
axes[1,2].barh(churn_plot["Segment"], churn_plot["churn_rate"], color=bar_colors, alpha=0.9)
axes[1,2].axvline(churn_rate, color="#DC2626", linestyle="--", linewidth=1.5,
                   label=f"Overall: {churn_rate:.1f}%")
axes[1,2].set_title("Churn Rate by Customer Segment (%)", fontweight="bold")
axes[1,2].set_xlabel("Churn Rate (%)")
axes[1,2].legend()

plt.tight_layout()
plt.savefig(os.path.join(PLOTS, "02_rfm_churn.png"))
plt.close()
print("    Saved: 02_rfm_churn.png")

# ── PARETO ANALYSIS ───────────────────────────────────────────────────────────
print("\n[8] Pareto analysis (top customers → % of revenue)...")

rfm_sorted  = rfm.sort_values("monetary", ascending=False).reset_index(drop=True)
rfm_sorted["cum_rev_pct"] = rfm_sorted["monetary"].cumsum() / rfm_sorted["monetary"].sum() * 100
rfm_sorted["cum_cust_pct"] = (rfm_sorted.index + 1) / len(rfm_sorted) * 100

# Find what % of customers = 80% of revenue
idx_80 = (rfm_sorted["cum_rev_pct"] >= 80).idxmax()
top_pct = rfm_sorted.loc[idx_80, "cum_cust_pct"]
print(f"    Top {top_pct:.1f}% of customers → 80% of revenue (Pareto validated)")

fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(rfm_sorted["cum_cust_pct"], rfm_sorted["cum_rev_pct"],
        color=PALETTE[0], linewidth=2)
ax.axhline(80, color="#DC2626", linestyle="--", linewidth=1, label="80% revenue")
ax.axvline(top_pct, color="#D97706", linestyle="--", linewidth=1,
           label=f"Top {top_pct:.1f}% customers")
ax.fill_between(rfm_sorted["cum_cust_pct"], rfm_sorted["cum_rev_pct"],
                alpha=0.1, color=PALETTE[0])
ax.set_xlabel("Cumulative % of Customers")
ax.set_ylabel("Cumulative % of Revenue")
ax.set_title("Pareto Analysis: Customer Revenue Concentration", fontweight="bold")
ax.legend()
ax.grid(True, alpha=0.4)
plt.tight_layout()
plt.savefig(os.path.join(PLOTS, "03_pareto.png"))
plt.close()
print("    Saved: 03_pareto.png")

print("\n✓ Step 3 complete. Run 04_dashboard_charts.py next.\n")
