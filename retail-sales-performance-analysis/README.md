# 🛒 Retail Sales Performance Analysis

Analysis of 2 years (2024–2025) of retail transaction data across 5 regions, 5 product categories, and 3 customer segments — to uncover revenue trends, top performers, and what's quietly eating into profit margins.

## 📌 Business Question

Which regions, categories, and customer segments drive the most revenue and profit — and how much is discounting actually costing us in margin?

## 📂 Dataset

- **Source:** Synthetically generated to mimic a real multi-region retail chain (script included in `scripts/generate_data.py`, fully reproducible)
- **Size:** ~56,000 transactions
- **Period:** Jan 2024 – Dec 2025
- **Fields:** Order ID, date, customer ID & segment, region, category, product, quantity, unit price, discount, gross/net sales, profit, payment method

## 🛠️ Tools Used

- **Python:** Pandas, NumPy for cleaning & aggregation
- **Matplotlib / Seaborn** for visualization
- **Jupyter Notebook** for exploratory analysis

## 🧹 Approach

1. **Cleaned** the raw data — removed duplicate transactions, handled missing payment methods, and engineered time-based fields (month, year, weekday).
2. **Calculated core KPIs** — total revenue, profit margin, order volume, and average order value.
3. **Analyzed trends** across time, region, category, customer segment, and discount level using grouped aggregations.
4. **Visualized findings** to make patterns immediately scannable for a non-technical stakeholder.

## 📊 Key Findings

| KPI | Value |
|---|---|
| Total Net Revenue | $25.7M |
| Total Profit | $7.6M |
| Profit Margin | 29.4% |
| Total Orders | 56,339 |
| Avg. Order Value | $456.68 |

**1. Revenue spikes every November–December** — a clear seasonal pattern tied to festive/holiday shopping, useful for inventory and staffing planning ahead of Q4.

![Monthly Revenue Trend](visuals/monthly_revenue_trend.png)

**2. Electronics drives the most revenue but isn't the most profitable** — it carries thinner margins than categories like Beauty & Personal Care, suggesting bundling opportunities with higher-margin accessories.

![Revenue by Category](visuals/revenue_by_category.png)

**3. The West region leads in both revenue and profit margin** — worth studying as a best-practice model to replicate in underperforming regions.

![Regional Performance](visuals/regional_performance.png)

**4. Consumers drive the majority of revenue**, but Corporate accounts have a disproportionately high average order value — a potential upsell segment.

![Customer Segment Share](visuals/customer_segment_share.png)

**5. Discounts above ~20% erode profit margin sharply** — deep blanket discounting is costing more than it's earning back in volume.

![Discount vs Margin](visuals/discount_vs_margin.png)

**6. Top 10 products by revenue** — a quick reference for what to never let go out of stock.

![Top 10 Products](visuals/top10_products.png)

## ✅ Recommendations

- Prioritize inventory and marketing spend ahead of Q4 to capture the seasonal demand spike.
- Bundle Electronics with higher-margin accessories to lift overall category profitability.
- Study the West region's operating practices and test replicating them in lower-margin regions.
- Cap blanket discounts at ~10–15%; reserve deeper discounts for targeted clearance of slow-moving stock.
- Explore a loyalty or account-management program for Corporate customers given their high average order value.

## 📁 Repository Structure

```
retail-sales-performance-analysis/
├── data/
│   ├── retail_sales_2024_2025.csv      # raw synthetic dataset
│   ├── retail_sales_cleaned.csv        # cleaned dataset used for analysis
│   └── kpi_summary.txt                 # exported KPI summary
├── notebooks/
│   └── retail_sales_analysis.ipynb     # full exploratory analysis, step by step
├── scripts/
│   ├── generate_data.py                # reproducible synthetic data generator
│   └── analysis.py                     # cleaning + KPI + chart generation script
├── visuals/                            # all exported chart PNGs
├── requirements.txt
└── README.md
```

## ▶️ How to Run

```bash
git clone https://github.com/<your-username>/retail-sales-performance-analysis.git
cd retail-sales-performance-analysis
pip install -r requirements.txt

# Regenerate the dataset (optional — it's already included in /data)
python scripts/generate_data.py

# Run the full analysis and regenerate all charts
python scripts/analysis.py

# Or explore interactively
jupyter notebook notebooks/retail_sales_analysis.ipynb
```

## 🔭 Next Steps

- Add a Power BI / Tableau dashboard version for interactive, non-technical stakeholder use
- Layer in a basic sales-forecasting model (e.g., Prophet or ARIMA) for 2026 projections
- Segment customers by RFM (Recency, Frequency, Monetary) for targeted retention campaigns

---
*This project uses a synthetically generated dataset for demonstration and portfolio purposes.*
