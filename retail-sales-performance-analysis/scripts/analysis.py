"""
Retail Sales Performance Analysis
Cleans the raw dataset, computes core KPIs, and generates all visuals
used in the README.
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 130

DATA_PATH = "/home/claude/retail-sales-performance-analysis/data/retail_sales_2024_2025.csv"
VIS_DIR = "/home/claude/retail-sales-performance-analysis/visuals"

# ---------------------------------------------------------------
# 1. LOAD & CLEAN
# ---------------------------------------------------------------
df = pd.read_csv(DATA_PATH, parse_dates=["OrderDate"])

print("Raw shape:", df.shape)
print("Missing values:\n", df.isna().sum())
print("Duplicate rows:", df.duplicated(subset=["OrderID"]).sum() - 0)  # OrderID isn't unique due to injected dupes

# Drop exact duplicate transactions (same OrderID + CustomerID + OrderDate + Product)
before = len(df)
df = df.drop_duplicates(subset=["OrderID", "CustomerID", "OrderDate", "Product"])
print(f"Removed {before - len(df)} duplicate rows")

# Fill missing PaymentMethod with "Unknown" (don't drop rows — sales data is still valid)
df["PaymentMethod"] = df["PaymentMethod"].fillna("Unknown")

# Derived time columns
df["Month"] = df["OrderDate"].dt.to_period("M").astype(str)
df["MonthName"] = df["OrderDate"].dt.strftime("%b %Y")
df["Weekday"] = df["OrderDate"].dt.day_name()
df["Year"] = df["OrderDate"].dt.year

df.to_csv("/home/claude/retail-sales-performance-analysis/data/retail_sales_cleaned.csv", index=False)

# ---------------------------------------------------------------
# 2. CORE KPIs
# ---------------------------------------------------------------
total_revenue = df["NetSales"].sum()
total_profit = df["Profit"].sum()
total_orders = df["OrderID"].nunique()
avg_order_value = df.groupby("OrderID")["NetSales"].sum().mean()
profit_margin = total_profit / total_revenue * 100

print("\n--- KPI SUMMARY ---")
print(f"Total Net Revenue:  ${total_revenue:,.0f}")
print(f"Total Profit:       ${total_profit:,.0f}")
print(f"Profit Margin:      {profit_margin:.1f}%")
print(f"Total Orders:       {total_orders:,}")
print(f"Avg Order Value:    ${avg_order_value:,.2f}")

# ---------------------------------------------------------------
# 3. MONTHLY REVENUE TREND (2024 vs 2025)
# ---------------------------------------------------------------
monthly = df.groupby([df["OrderDate"].dt.year, df["OrderDate"].dt.month])["NetSales"].sum()
monthly.index = monthly.index.set_names(["Year", "MonthNum"])
monthly = monthly.reset_index()
month_labels = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

fig, ax = plt.subplots(figsize=(10, 5))
for yr, grp in monthly.groupby("Year"):
    ax.plot(grp["MonthNum"], grp["NetSales"] / 1000, marker="o", label=str(yr), linewidth=2.2)
ax.set_xticks(range(1, 13))
ax.set_xticklabels(month_labels)
ax.set_ylabel("Net Sales ($ thousands)")
ax.set_title("Monthly Revenue Trend: 2024 vs 2025", fontsize=13, fontweight="bold")
ax.legend(title="Year")
plt.tight_layout()
plt.savefig(f"{VIS_DIR}/monthly_revenue_trend.png")
plt.close()

# ---------------------------------------------------------------
# 4. REVENUE BY CATEGORY
# ---------------------------------------------------------------
cat_rev = df.groupby("Category")["NetSales"].sum().sort_values(ascending=False)

fig, ax = plt.subplots(figsize=(8, 5))
sns.barplot(x=cat_rev.values / 1000, y=cat_rev.index, ax=ax, palette="crest")
ax.set_xlabel("Net Sales ($ thousands)")
ax.set_ylabel("")
ax.set_title("Revenue by Product Category", fontsize=13, fontweight="bold")
for i, v in enumerate(cat_rev.values / 1000):
    ax.text(v + 5, i, f"${v:,.0f}K", va="center", fontsize=9)
plt.tight_layout()
plt.savefig(f"{VIS_DIR}/revenue_by_category.png")
plt.close()

# ---------------------------------------------------------------
# 5. REGIONAL PERFORMANCE (Revenue & Profit Margin)
# ---------------------------------------------------------------
region_perf = df.groupby("Region").agg(Revenue=("NetSales", "sum"),
                                        Profit=("Profit", "sum")).reset_index()
region_perf["MarginPct"] = region_perf["Profit"] / region_perf["Revenue"] * 100
region_perf = region_perf.sort_values("Revenue", ascending=False)

fig, ax1 = plt.subplots(figsize=(9, 5.5))
bars = ax1.bar(region_perf["Region"], region_perf["Revenue"] / 1000, color="#2E86AB", label="Revenue ($K)")
ax1.set_ylabel("Net Sales ($ thousands)", color="#2E86AB")
ax1.set_title("Regional Performance: Revenue vs Profit Margin", fontsize=13, fontweight="bold")

ax2 = ax1.twinx()
ax2.plot(region_perf["Region"], region_perf["MarginPct"], color="#E76F51",
         marker="o", linewidth=2.5, label="Profit Margin (%)")
ax2.set_ylabel("Profit Margin (%)", color="#E76F51")
ax2.set_ylim(0, region_perf["MarginPct"].max() * 1.4)

plt.tight_layout()
plt.savefig(f"{VIS_DIR}/regional_performance.png")
plt.close()

# ---------------------------------------------------------------
# 6. CUSTOMER SEGMENT CONTRIBUTION
# ---------------------------------------------------------------
seg = df.groupby("CustomerSegment")["NetSales"].sum().sort_values(ascending=False)

fig, ax = plt.subplots(figsize=(6.5, 6.5))
colors = sns.color_palette("crest", len(seg))
wedges, texts, autotexts = ax.pie(seg.values, labels=seg.index, autopct="%1.1f%%",
                                    startangle=90, colors=colors,
                                    wedgeprops={"edgecolor": "white", "linewidth": 1.5})
ax.set_title("Revenue Share by Customer Segment", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(f"{VIS_DIR}/customer_segment_share.png")
plt.close()

# ---------------------------------------------------------------
# 7. TOP 10 PRODUCTS BY REVENUE
# ---------------------------------------------------------------
top_products = df.groupby("Product")["NetSales"].sum().sort_values(ascending=False).head(10)

fig, ax = plt.subplots(figsize=(8, 5.5))
sns.barplot(x=top_products.values / 1000, y=top_products.index, ax=ax, palette="mako")
ax.set_xlabel("Net Sales ($ thousands)")
ax.set_ylabel("")
ax.set_title("Top 10 Products by Revenue", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(f"{VIS_DIR}/top10_products.png")
plt.close()

# ---------------------------------------------------------------
# 8. DISCOUNT vs PROFIT MARGIN RELATIONSHIP
# ---------------------------------------------------------------
disc_bins = pd.cut(df["Discount"], bins=[-0.01, 0, 0.10, 0.20, 0.35],
                    labels=["0%", "1-10%", "11-20%", "21-35%"])
disc_analysis = df.groupby(disc_bins, observed=True).apply(
    lambda g: g["Profit"].sum() / g["NetSales"].sum() * 100
)

fig, ax = plt.subplots(figsize=(7.5, 5))
sns.barplot(x=disc_analysis.index.astype(str), y=disc_analysis.values, ax=ax, palette="flare")
ax.set_xlabel("Discount Band")
ax.set_ylabel("Profit Margin (%)")
ax.set_title("Profit Margin Erosion by Discount Level", fontsize=13, fontweight="bold")
for i, v in enumerate(disc_analysis.values):
    ax.text(i, v + 0.5, f"{v:.1f}%", ha="center", fontsize=9)
plt.tight_layout()
plt.savefig(f"{VIS_DIR}/discount_vs_margin.png")
plt.close()

print("\nAll visuals saved to /visuals")

# ---------------------------------------------------------------
# 9. Export summary KPIs to a small text file for README reference
# ---------------------------------------------------------------
with open("/home/claude/retail-sales-performance-analysis/data/kpi_summary.txt", "w") as f:
    f.write(f"Total Net Revenue: ${total_revenue:,.0f}\n")
    f.write(f"Total Profit: ${total_profit:,.0f}\n")
    f.write(f"Profit Margin: {profit_margin:.1f}%\n")
    f.write(f"Total Orders: {total_orders:,}\n")
    f.write(f"Avg Order Value: ${avg_order_value:,.2f}\n")
    f.write(f"\nTop Category: {cat_rev.index[0]} (${cat_rev.iloc[0]:,.0f})\n")
    f.write(f"Top Region: {region_perf.iloc[0]['Region']} (${region_perf.iloc[0]['Revenue']:,.0f})\n")
    f.write(f"Best Margin Region: {region_perf.sort_values('MarginPct', ascending=False).iloc[0]['Region']} "
            f"({region_perf['MarginPct'].max():.1f}%)\n")
