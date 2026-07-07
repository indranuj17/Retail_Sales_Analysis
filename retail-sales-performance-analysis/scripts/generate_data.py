"""
Generates a synthetic retail sales transactions dataset.
Mimics a multi-region retail chain over 2 years (2024-2025).
"""
import numpy as np
import pandas as pd

np.random.seed(42)

N_ROWS = 55000
START_DATE = pd.Timestamp("2024-01-01")
END_DATE = pd.Timestamp("2025-12-31")

regions = ["North", "South", "East", "West", "Central"]
region_weights = [0.22, 0.20, 0.18, 0.25, 0.15]

categories = {
    "Electronics": ["Smartphone", "Laptop", "Headphones", "Smartwatch", "Tablet"],
    "Apparel": ["T-Shirt", "Jeans", "Jacket", "Sneakers", "Dress"],
    "Home & Kitchen": ["Blender", "Cookware Set", "Vacuum Cleaner", "Air Fryer", "Bedsheet Set"],
    "Beauty & Personal Care": ["Shampoo", "Face Cream", "Perfume", "Makeup Kit", "Trimmer"],
    "Sports & Fitness": ["Yoga Mat", "Dumbbells", "Running Shoes", "Cycling Helmet", "Treadmill"],
}

# base price ranges per category (min, max) in USD
price_ranges = {
    "Electronics": (40, 1200),
    "Apparel": (10, 120),
    "Home & Kitchen": (15, 300),
    "Beauty & Personal Care": (5, 90),
    "Sports & Fitness": (10, 600),
}

customer_segments = ["Consumer", "Small Business", "Corporate"]
segment_weights = [0.6, 0.25, 0.15]

payment_methods = ["Credit Card", "Debit Card", "UPI/Wallet", "Cash on Delivery", "Net Banking"]
payment_weights = [0.32, 0.22, 0.28, 0.10, 0.08]

# Generate random dates with a mild seasonal boost around Nov-Dec (festive/holiday sales)
date_range_days = (END_DATE - START_DATE).days
raw_days = np.random.randint(0, date_range_days + 1, size=N_ROWS)
dates = START_DATE + pd.to_timedelta(raw_days, unit="D")

month = dates.month
seasonal_boost_mask = np.isin(month, [11, 12])
# duplicate ~15% extra rows for boosted months by resampling some indices
boost_idx = np.random.choice(np.where(seasonal_boost_mask)[0],
                              size=int(0.15 * seasonal_boost_mask.sum()),
                              replace=True)
extra_dates = dates[boost_idx]

all_dates = np.concatenate([dates.values, extra_dates.values])
n_total = len(all_dates)

region_col = np.random.choice(regions, size=n_total, p=region_weights)
category_col = np.random.choice(list(categories.keys()), size=n_total)

product_col = []
unit_price_col = []
for cat in category_col:
    prod = np.random.choice(categories[cat])
    lo, hi = price_ranges[cat]
    price = round(np.random.uniform(lo, hi), 2)
    product_col.append(prod)
    unit_price_col.append(price)

quantity_col = np.random.choice([1, 2, 3, 4, 5], size=n_total, p=[0.45, 0.25, 0.15, 0.10, 0.05])
segment_col = np.random.choice(customer_segments, size=n_total, p=segment_weights)
payment_col = np.random.choice(payment_methods, size=n_total, p=payment_weights)

# Discounts: more common in Nov/Dec and for Apparel
month_arr = pd.to_datetime(all_dates).month
base_discount = np.random.choice([0, 0.05, 0.10, 0.15, 0.20], size=n_total,
                                  p=[0.45, 0.20, 0.15, 0.12, 0.08])
festive_extra = np.where(np.isin(month_arr, [11, 12]), 0.05, 0.0)
discount_col = np.clip(base_discount + festive_extra, 0, 0.35)

unit_price_arr = np.array(unit_price_col)
quantity_arr = quantity_col
gross_sales = unit_price_arr * quantity_arr
discount_amount = gross_sales * discount_col
net_sales = gross_sales - discount_amount

# Cost of goods ~ 55-75% of unit price depending on category (for profit calc)
cost_ratio_map = {
    "Electronics": 0.72,
    "Apparel": 0.55,
    "Home & Kitchen": 0.62,
    "Beauty & Personal Care": 0.50,
    "Sports & Fitness": 0.60,
}
cost_ratio = np.array([cost_ratio_map[c] for c in category_col])
cost = unit_price_arr * quantity_arr * cost_ratio
profit = net_sales - cost

customer_id = np.random.randint(10000, 10000 + 9000, size=n_total)  # simulate repeat customers

df = pd.DataFrame({
    "OrderID": np.arange(100001, 100001 + n_total),
    "OrderDate": pd.to_datetime(all_dates),
    "CustomerID": customer_id,
    "CustomerSegment": segment_col,
    "Region": region_col,
    "Category": category_col,
    "Product": product_col,
    "Quantity": quantity_arr,
    "UnitPrice": unit_price_arr,
    "Discount": np.round(discount_col, 2),
    "GrossSales": np.round(gross_sales, 2),
    "NetSales": np.round(net_sales, 2),
    "Profit": np.round(profit, 2),
    "PaymentMethod": payment_col,
})

# Inject a small amount of realistic messiness for the cleaning step of the analysis
n_missing = int(0.01 * len(df))
missing_idx = np.random.choice(df.index, size=n_missing, replace=False)
df.loc[missing_idx, "PaymentMethod"] = np.nan

n_dupe = int(0.003 * len(df))
dupes = df.sample(n=n_dupe, random_state=1)
df = pd.concat([df, dupes], ignore_index=True)

df = df.sort_values("OrderDate").reset_index(drop=True)

df.to_csv("/home/claude/retail-sales-performance-analysis/data/retail_sales_2024_2025.csv", index=False)
print(f"Generated {len(df):,} rows -> data/retail_sales_2024_2025.csv")
print(df.head())
