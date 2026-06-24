"""
Generate realistic e-commerce transactional dataset
Mimics the UCI Online Retail dataset structure
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

np.random.seed(42)
random.seed(42)

# ── Products catalogue ────────────────────────────────────────────────────────
products = [
    ("84077",  "World War 2 Gliders Asstd Designs",      0.21, "Toys"),
    ("22492",  "Mini Paint Set Vintage",                  0.65, "Crafts"),
    ("85123A", "White Hanging Heart T-Light Holder",      2.55, "Home Decor"),
    ("71053",  "White Metal Lantern",                     3.39, "Home Decor"),
    ("84029G", "Knitted Union Flag Hot Water Bottle",     3.39, "Gifts"),
    ("84029E", "Red Woolly Hottie White Heart",           3.39, "Gifts"),
    ("22752",  "Felt Christmas Tree With Star",           2.10, "Seasonal"),
    ("21730",  "Advent Calendar Gingham Sack",            1.25, "Seasonal"),
    ("22633",  "Hand Warmer Union Jack",                  1.85, "Accessories"),
    ("22632",  "Hand Warmer Red Polka Dot",               1.85, "Accessories"),
    ("21212",  "Pack Of 6 Birdy Gift Tags",               0.85, "Stationery"),
    ("21705",  "Bag 500g Funky Shaped Pasta",             1.65, "Food"),
    ("20725",  "Lunch Bag Red Retrospot",                 1.65, "Kitchen"),
    ("23203",  "Jumbo Bag Strawberry",                    1.65, "Kitchen"),
    ("22423",  "Regency Cakestand 3 Tier",               12.75, "Kitchen"),
    ("47566",  "Party Bunting",                           4.95, "Party"),
    ("20727",  "Lunch Bag Black Skull",                   1.65, "Kitchen"),
    ("22386",  "Jumbo Bag Pink Polkadot",                 1.65, "Kitchen"),
    ("85099B", "Jumbo Bag Red Retrospot",                 1.65, "Kitchen"),
    ("22197",  "Popcorn Holder",                          0.85, "Party"),
    ("84991",  "60 Teatime Fairy Cake Cases",             0.55, "Kitchen"),
    ("22111",  "Scottie Dog Hot Water Bottle",            4.95, "Gifts"),
    ("22469",  "Heart Of Wicker Small",                   1.65, "Home Decor"),
    ("22470",  "Heart Of Wicker Large",                   2.95, "Home Decor"),
    ("22506",  "Flower Fairy Candle",                     1.25, "Home Decor"),
    ("22551",  "Plasters In Tin Circus Parade",           1.65, "Accessories"),
    ("22086",  "Rabbit Night Light",                      2.95, "Kids"),
    ("22720",  "Set Of 3 Cake Tins Pantry Design",        4.95, "Kitchen"),
    ("22721",  "Botanical Gardens Jigsaw",                3.75, "Toys"),
    ("23274",  "Stockings Christmas Fairisle",            2.45, "Seasonal"),
]

countries = {
    "United Kingdom": 0.82,
    "Germany":        0.04,
    "France":         0.03,
    "Netherlands":    0.02,
    "Australia":      0.015,
    "Spain":          0.015,
    "Belgium":        0.01,
    "Switzerland":    0.01,
    "Portugal":       0.005,
    "Norway":         0.005,
}

country_list   = list(countries.keys())
country_weights = list(countries.values())

# ── Date range: 2022-01-01 to 2023-12-31 ─────────────────────────────────────
start_date = datetime(2022, 1, 1)
end_date   = datetime(2023, 12, 31)
date_range = (end_date - start_date).days

def rand_date():
    d = start_date + timedelta(days=random.randint(0, date_range))
    # Heavier traffic on weekdays
    while d.weekday() in (5, 6) and random.random() < 0.6:
        d = start_date + timedelta(days=random.randint(0, date_range))
    # Nov–Dec spike (Christmas)
    if d.month in (11, 12):
        if random.random() < 0.5:
            return d
        else:
            return start_date + timedelta(days=random.randint(0, date_range))
    return d

# ── Customer base ─────────────────────────────────────────────────────────────
n_customers = 4500
customer_ids = [f"C{str(i).zfill(5)}" for i in range(10000, 10000 + n_customers)]

# Assign country per customer (sticky)
customer_country = {
    cid: random.choices(country_list, weights=country_weights, k=1)[0]
    for cid in customer_ids
}

# Purchase frequency per customer (power-law distribution)
purchase_freq = np.random.zipf(1.8, n_customers)
purchase_freq = np.clip(purchase_freq, 1, 40)

# ── Generate invoices ─────────────────────────────────────────────────────────
rows = []
invoice_num = 500000

for idx, cid in enumerate(customer_ids):
    n_invoices = int(purchase_freq[idx])
    for _ in range(n_invoices):
        invoice_num += 1
        inv_date = rand_date()
        country  = customer_country[cid]

        # Items per invoice
        n_items = random.choices([1, 2, 3, 4, 5, 6], weights=[30, 25, 20, 12, 8, 5])[0]
        chosen  = random.sample(products, min(n_items, len(products)))

        for prod_id, desc, unit_price, category in chosen:
            qty = random.choices(
                [1, 2, 3, 6, 12, 24],
                weights=[25, 25, 20, 15, 10, 5]
            )[0]

            # ~5% chance of return (negative qty, prefixed invoice)
            is_return = random.random() < 0.05
            if is_return:
                inv_id = f"C{invoice_num}"
                qty    = -qty
            else:
                inv_id = str(invoice_num)

            rows.append({
                "InvoiceNo":   inv_id,
                "StockCode":   prod_id,
                "Description": desc,
                "Quantity":    qty,
                "InvoiceDate": inv_date.strftime("%Y-%m-%d %H:%M:%S"),
                "UnitPrice":   round(unit_price * random.uniform(0.95, 1.05), 2),
                "CustomerID":  cid,
                "Country":     country,
                "Category":    category,
            })

# Add ~3% rows with missing CustomerID (guests)
n_guest = int(len(rows) * 0.03)
guest_sample = random.sample(range(len(rows)), n_guest)
for i in guest_sample:
    rows[i]["CustomerID"] = np.nan

df = pd.DataFrame(rows)

# Shuffle rows
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

out_path = os.path.join(os.path.dirname(__file__), "raw", "online_retail.csv")
df.to_csv(out_path, index=False)

print(f"Dataset generated: {len(df):,} rows × {len(df.columns)} columns")
print(f"Customers: {df['CustomerID'].nunique():,}")
print(f"Date range: {df['InvoiceDate'].min()} → {df['InvoiceDate'].max()}")
print(f"Saved to: {out_path}")
