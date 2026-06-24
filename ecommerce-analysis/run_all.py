"""
run_all.py  —  Master pipeline runner
E-Commerce Sales & Customer Churn Analysis

Run this single file to execute the entire project:
    python run_all.py

Steps:
    1. Generate dataset
    2. Clean & EDA
    3. SQL analysis
    4. RFM & Churn
    5. Dashboard charts
"""

import subprocess
import sys
import os
import time

BASE = os.path.dirname(os.path.abspath(__file__))

steps = [
    ("Generating dataset",         os.path.join(BASE, "data", "generate_dataset.py")),
    ("Data cleaning & EDA",        os.path.join(BASE, "notebooks", "01_data_cleaning.py")),
    ("SQL business analysis",      os.path.join(BASE, "notebooks", "02_sql_analysis.py")),
    ("RFM segmentation & churn",   os.path.join(BASE, "notebooks", "03_rfm_churn_analysis.py")),
    ("Dashboard charts",           os.path.join(BASE, "notebooks", "04_dashboard_charts.py")),
]

print("\n" + "═" * 60)
print("  E-COMMERCE ANALYSIS — FULL PIPELINE")
print("═" * 60 + "\n")

total_start = time.time()

for i, (label, script) in enumerate(steps, 1):
    print(f"[{i}/{len(steps)}] {label}...")
    start = time.time()
    result = subprocess.run(
        [sys.executable, script],
        capture_output=True, text=True
    )
    elapsed = time.time() - start

    if result.returncode != 0:
        print(f"  ✗ FAILED in {elapsed:.1f}s")
        print(result.stderr[-800:])
        sys.exit(1)
    else:
        # Print last 2 lines of output as confirmation
        lines = [l for l in result.stdout.strip().split("\n") if l.strip()]
        for line in lines[-2:]:
            print(f"    {line}")
        print(f"  ✓ Done in {elapsed:.1f}s\n")

total = time.time() - total_start
print("═" * 60)
print(f"  Pipeline complete in {total:.1f}s")
print("═" * 60)
print("""
Outputs:
  data/processed/clean_sales.csv      — Cleaned transaction data
  data/processed/rfm_segments.csv     — Customer RFM scores & segments
  data/processed/sql_results.xlsx     — All 12 SQL query results
  data/processed/ecommerce.db         — SQLite database
  dashboard/screenshots/              — 9 publication-ready charts

Next steps:
  • Open sql_results.xlsx to review all business KPIs
  • Import rfm_segments.csv into Power BI / Tableau for the dashboard
  • Push this folder to GitHub
""")
