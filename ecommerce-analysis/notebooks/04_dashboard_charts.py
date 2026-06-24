"""
04_dashboard_charts.py
E-Commerce Sales & Customer Churn Analysis
Step 4: Publication-Ready Dashboard Charts
Author: Dinesh | GitHub: your-username
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
import seaborn as sns
import os
import warnings
warnings.filterwarnings("ignore")

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC  = os.path.join(BASE, "data", "processed")
PLOTS = os.path.join(BASE, "dashboard", "screenshots")

# ── Style ─────────────────────────────────────────────────────────────────────
BLUE  = "#2563EB"
GREEN = "#16A34A"
AMBER = "#D97706"
RED   = "#DC2626"
PURP  = "#7C3AED"
TEAL  = "#0891B2"
GRAY  = "#64748B"
LIGHT = "#F1F5F9"

plt.rcParams.update({
    "figure.dpi":       150,
    "savefig.bbox":     "tight",
    "savefig.facecolor":"white",
    "axes.spines.top":  False,
    "axes.spines.right":False,
    "font.size":        11,
})

print("=" * 60)
print("  E-COMMERCE ANALYSIS — STEP 4: DASHBOARD CHARTS")
print("=" * 60)

# ── Load data ─────────────────────────────────────────────────────────────────
df  = pd.read_csv(os.path.join(PROC, "clean_sales.csv"), parse_dates=["InvoiceDate"])
rfm = pd.read_csv(os.path.join(PROC, "rfm_segments.csv"))

df["CustomerID"] = df["CustomerID"].astype(str)
monthly = df.groupby("YearMonth")["TotalPrice"].sum().reset_index()
monthly.columns = ["Month", "Revenue"]

# ────────────────────────────────────────────────────────────────────────────
# CHART 1 — Executive KPI Summary
# ────────────────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 4, figsize=(18, 3.5))
fig.suptitle("Executive KPI Dashboard | 2022–2023", fontsize=14, fontweight="bold", y=1.02)
fig.patch.set_facecolor("white")

kpi_data = [
    ("Total Revenue",         f"£{df['TotalPrice'].sum()/1000:.1f}K",    BLUE),
    ("Total Orders",          f"{df['InvoiceNo'].nunique():,}",            GREEN),
    ("Unique Customers",      f"{df['CustomerID'].nunique():,}",           PURP),
    ("Avg Order Value",       f"£{df.groupby('InvoiceNo')['TotalPrice'].sum().mean():.2f}", AMBER),
]

for ax, (label, value, color) in zip(axes, kpi_data):
    ax.set_facecolor(LIGHT)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.text(0.5, 0.65, value, ha="center", va="center",
            fontsize=28, fontweight="bold", color=color, transform=ax.transAxes)
    ax.text(0.5, 0.25, label, ha="center", va="center",
            fontsize=11, color=GRAY, transform=ax.transAxes)
    for spine in ax.spines.values():
        spine.set_visible(False)
    # Color bar at top
    ax.add_patch(mpatches.FancyBboxPatch((0.05, 0.88), 0.9, 0.08,
                 boxstyle="round,pad=0.01", transform=ax.transAxes,
                 facecolor=color, edgecolor="none", clip_on=False))

plt.tight_layout()
plt.savefig(os.path.join(PLOTS, "04_kpi_cards.png"))
plt.close()
print("[*] Saved: 04_kpi_cards.png")

# ────────────────────────────────────────────────────────────────────────────
# CHART 2 — Monthly Revenue Trend (line + bar)
# ────────────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(14, 5))

bars = ax.bar(range(len(monthly)), monthly["Revenue"] / 1000,
              color=[BLUE if "2022" in m else TEAL for m in monthly["Month"]],
              alpha=0.75, width=0.7, label="Monthly Revenue")
ax.plot(range(len(monthly)), monthly["Revenue"] / 1000,
        color=RED, linewidth=1.5, marker="o", markersize=4, label="Trend")

# 3-month rolling avg
rolling = monthly["Revenue"].rolling(3).mean() / 1000
ax.plot(range(len(monthly)), rolling, color=AMBER, linewidth=1.5,
        linestyle="--", label="3M Rolling Avg")

ax.set_xticks(range(len(monthly)))
ax.set_xticklabels(monthly["Month"], rotation=45, ha="right", fontsize=8)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.0f}K"))
ax.set_title("Monthly Revenue Trend (2022–2023)", fontsize=13, fontweight="bold")
ax.set_ylabel("Revenue (£000s)")
ax.legend()
ax.grid(axis="y", alpha=0.3)

# Shade 2022 / 2023
ax.axvspan(-0.5, 11.5, alpha=0.04, color=BLUE)
ax.axvspan(11.5, 23.5, alpha=0.04, color=TEAL)
ax.text(5.5, monthly["Revenue"].max()*0.85/1000, "2022", fontsize=10,
        color=BLUE, alpha=0.5, ha="center")
ax.text(17.5, monthly["Revenue"].max()*0.85/1000, "2023", fontsize=10,
        color=TEAL, alpha=0.5, ha="center")

plt.tight_layout()
plt.savefig(os.path.join(PLOTS, "05_monthly_revenue.png"))
plt.close()
print("[*] Saved: 05_monthly_revenue.png")

# ────────────────────────────────────────────────────────────────────────────
# CHART 3 — Customer Segment Bubble Chart (RFM)
# ────────────────────────────────────────────────────────────────────────────
seg_stats = rfm.groupby("Segment").agg(
    count     = ("CustomerID", "count"),
    avg_freq  = ("frequency",  "mean"),
    avg_rec   = ("recency",    "mean"),
    avg_mon   = ("monetary",   "mean"),
).reset_index()

seg_colors_map = {
    "Champions":          BLUE,
    "Loyal Customers":    GREEN,
    "Potential Loyalists":TEAL,
    "Recent Customers":   PURP,
    "Needs Attention":    AMBER,
    "At Risk":            "#EA580C",
    "Cannot Lose Them":   RED,
    "Hibernating":        GRAY,
    "Lost":               "#334155",
}

fig, ax = plt.subplots(figsize=(12, 7))

for _, row in seg_stats.iterrows():
    color = seg_colors_map.get(row["Segment"], GRAY)
    size  = row["count"] * 3
    ax.scatter(row["avg_rec"], row["avg_freq"], s=size, color=color,
               alpha=0.8, edgecolors="white", linewidth=0.8)
    ax.annotate(row["Segment"], (row["avg_rec"], row["avg_freq"]),
                fontsize=8, ha="center", va="bottom",
                xytext=(0, 8), textcoords="offset points", color=color)

ax.axvline(rfm["recency"].median(), color=GRAY, linestyle="--",
           linewidth=0.8, alpha=0.5, label="Median recency")
ax.axhline(rfm["frequency"].median(), color=GRAY, linestyle=":",
           linewidth=0.8, alpha=0.5, label="Median frequency")

ax.set_xlabel("Recency (days since last purchase) — lower is better", fontsize=11)
ax.set_ylabel("Frequency (number of orders)", fontsize=11)
ax.set_title("Customer Segments: Recency vs Frequency\n(bubble size = number of customers)",
             fontsize=13, fontweight="bold")
ax.legend(fontsize=9)
ax.grid(alpha=0.2)
ax.invert_xaxis()

plt.tight_layout()
plt.savefig(os.path.join(PLOTS, "06_segment_bubble.png"))
plt.close()
print("[*] Saved: 06_segment_bubble.png")

# ────────────────────────────────────────────────────────────────────────────
# CHART 4 — Revenue Waterfall (Quarterly)
# ────────────────────────────────────────────────────────────────────────────
qrev = df.groupby("Quarter")["TotalPrice"].sum().reset_index()
qrev.columns = ["Quarter", "Revenue"]
qrev["Change"] = qrev["Revenue"].diff().fillna(qrev["Revenue"].iloc[0])

fig, ax = plt.subplots(figsize=(12, 5))

running = 0
for i, (_, row) in enumerate(qrev.iterrows()):
    color = GREEN if row["Change"] >= 0 else RED
    ax.bar(i, row["Change"], bottom=running if i > 0 else 0,
           color=color, alpha=0.85, width=0.55)
    running = row["Revenue"]
    ax.text(i, row["Revenue"] + 500, f"£{row['Revenue']/1000:.1f}K",
            ha="center", fontsize=8, fontweight="bold",
            color=GREEN if row["Change"] >= 0 else RED)

ax.set_xticks(range(len(qrev)))
ax.set_xticklabels(qrev["Quarter"], fontsize=9)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x/1000:.0f}K"))
ax.set_title("Quarterly Revenue Waterfall Chart", fontsize=13, fontweight="bold")
ax.set_ylabel("Revenue (£)")
green_p = mpatches.Patch(color=GREEN, label="Growth quarter")
red_p   = mpatches.Patch(color=RED,   label="Decline quarter")
ax.legend(handles=[green_p, red_p])
ax.grid(axis="y", alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(PLOTS, "07_quarterly_waterfall.png"))
plt.close()
print("[*] Saved: 07_quarterly_waterfall.png")

# ────────────────────────────────────────────────────────────────────────────
# CHART 5 — Churn Cohort Heatmap (simplified)
# ────────────────────────────────────────────────────────────────────────────
df["cohort_month"] = df.groupby("CustomerID")["InvoiceDate"].transform("min").dt.to_period("M").astype(str)
df["order_month"]  = df["InvoiceDate"].dt.to_period("M").astype(str)

cohort_data = df.groupby(["cohort_month", "order_month"])["CustomerID"].nunique().reset_index()
cohort_pivot = cohort_data.pivot(index="cohort_month", columns="order_month", values="CustomerID").fillna(0)

# Retention: divide each row by first month count
cohort_size  = cohort_pivot.iloc[:, 0]
cohort_pct   = cohort_pivot.divide(cohort_size, axis=0) * 100

# Keep first 12 cohorts and 8 periods for readability
cohort_pct = cohort_pct.iloc[:12, :8].round(1)

fig, ax = plt.subplots(figsize=(14, 7))
sns.heatmap(cohort_pct, annot=True, fmt=".0f", cmap="Blues",
            linewidths=0.4, linecolor="white", ax=ax,
            cbar_kws={"label": "Retention %"},
            annot_kws={"size": 8})
ax.set_title("Customer Retention Cohort Heatmap (%)\n(Row = acquisition month, Column = active month)",
             fontsize=13, fontweight="bold")
ax.set_xlabel("Active Month")
ax.set_ylabel("Cohort (Acquisition Month)")
plt.xticks(rotation=45, ha="right", fontsize=8)
plt.yticks(rotation=0, fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(PLOTS, "08_cohort_heatmap.png"))
plt.close()
print("[*] Saved: 08_cohort_heatmap.png")

# ────────────────────────────────────────────────────────────────────────────
# CHART 6 — Full Summary Dashboard (combined for portfolio)
# ────────────────────────────────────────────────────────────────────────────
fig = plt.figure(figsize=(20, 14))
fig.suptitle("E-Commerce Sales & Customer Analytics Dashboard\n2022–2023 | Dinesh",
             fontsize=15, fontweight="bold", y=0.98)

gs = fig.add_gridspec(3, 3, hspace=0.45, wspace=0.35)

# ── A: Monthly Revenue ────────────────────────────────────────────────────────
ax1 = fig.add_subplot(gs[0, :2])
ax1.bar(range(len(monthly)), monthly["Revenue"]/1000,
        color=[BLUE if "2022" in m else TEAL for m in monthly["Month"]],
        alpha=0.75, width=0.7)
rolling = monthly["Revenue"].rolling(3).mean()/1000
ax1.plot(range(len(monthly)), rolling, color=RED, linewidth=1.5,
         linestyle="--", label="3M Rolling Avg")
ax1.set_xticks(range(len(monthly)))
ax1.set_xticklabels(monthly["Month"], rotation=60, ha="right", fontsize=6)
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.0f}K"))
ax1.set_title("Monthly Revenue Trend", fontweight="bold", fontsize=10)
ax1.legend(fontsize=8)
ax1.grid(axis="y", alpha=0.3)

# ── B: Country Revenue ────────────────────────────────────────────────────────
ax2 = fig.add_subplot(gs[0, 2])
country_rev = df.groupby("Country")["TotalPrice"].sum().sort_values().tail(7)
ax2.barh(country_rev.index, country_rev.values/1000, color=TEAL, alpha=0.85)
ax2.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.0f}K"))
ax2.set_title("Revenue by Country", fontweight="bold", fontsize=10)
ax2.grid(axis="x", alpha=0.3)

# ── C: Segment Donut ─────────────────────────────────────────────────────────
ax3 = fig.add_subplot(gs[1, 0])
seg_cnt = rfm["Segment"].value_counts()
seg_cols_list = [seg_colors_map.get(s, GRAY) for s in seg_cnt.index]
wedges, texts, autotexts = ax3.pie(
    seg_cnt.values, labels=None, autopct="%1.0f%%",
    colors=seg_cols_list, pctdistance=0.75,
    wedgeprops=dict(width=0.55),
    startangle=90)
for t in autotexts:
    t.set_fontsize(7)
ax3.set_title("Customer Segments", fontweight="bold", fontsize=10)
legend_handles = [mpatches.Patch(color=seg_colors_map.get(s, GRAY), label=s)
                  for s in seg_cnt.index]
ax3.legend(handles=legend_handles, loc="lower center",
           bbox_to_anchor=(0.5, -0.35), ncol=2, fontsize=6)

# ── D: Category Revenue ───────────────────────────────────────────────────────
ax4 = fig.add_subplot(gs[1, 1])
cat_rev = df.groupby("Category")["TotalPrice"].sum().sort_values(ascending=False)
colors_cat = [BLUE, GREEN, TEAL, PURP, AMBER, RED, GRAY, "#94A3B8", "#CBD5E1", "#E2E8F0"]
ax4.bar(range(len(cat_rev)), cat_rev.values/1000, color=colors_cat[:len(cat_rev)], alpha=0.85)
ax4.set_xticks(range(len(cat_rev)))
ax4.set_xticklabels(cat_rev.index, rotation=35, ha="right", fontsize=7)
ax4.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.0f}K"))
ax4.set_title("Revenue by Category", fontweight="bold", fontsize=10)
ax4.grid(axis="y", alpha=0.3)

# ── E: Churn pie ─────────────────────────────────────────────────────────────
ax5 = fig.add_subplot(gs[1, 2])
churn_counts = [rfm["churned"].sum(), (~rfm["churned"]).sum()]
ax5.pie(churn_counts, labels=["Churned", "Active"],
        autopct="%1.1f%%", colors=[RED, GREEN],
        startangle=90, textprops={"fontsize": 9})
ax5.set_title(f"Churn Rate (90d)", fontweight="bold", fontsize=10)

# ── F: Top Products ───────────────────────────────────────────────────────────
ax6 = fig.add_subplot(gs[2, :])
top_prod = df.groupby("Description")["TotalPrice"].sum().sort_values(ascending=False).head(10)
bar_colors = [BLUE, GREEN, TEAL, PURP, AMBER, RED, GRAY,
              "#0E7490", "#9333EA", "#B45309"]
ax6.barh(top_prod.index[::-1], top_prod.values[::-1]/1000,
         color=bar_colors, alpha=0.85)
ax6.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"£{x:.0f}K"))
ax6.set_title("Top 10 Products by Revenue", fontweight="bold", fontsize=10)
ax6.grid(axis="x", alpha=0.3)
for i, v in enumerate(top_prod.values[::-1]):
    ax6.text(v/1000 + 0.3, i, f"£{v/1000:.1f}K", va="center", fontsize=8)

plt.savefig(os.path.join(PLOTS, "00_full_dashboard.png"), dpi=150)
plt.close()
print("[*] Saved: 00_full_dashboard.png")

print(f"\n✓ Step 4 complete — all {len(os.listdir(PLOTS))} charts saved to dashboard/screenshots/\n")
