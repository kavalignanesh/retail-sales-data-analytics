# Retail Sales Analysis

> This report uses a reproducible fictional sample dataset. Revenue is sales after discounts; product costs, returns, and profit are not modeled.

## Executive summary

- **Net revenue:** $1,118,948.34
- **Gross sales before discounts:** $1,211,132.75
- **Orders:** 651
- **Customers:** 175
- **Units sold:** 5,895
- **Average order value:** $1,718.81
- **Discount rate:** 7.6% of gross sales

## Data quality

Loaded 1,680 raw rows and retained 1,676 after removing duplicates and invalid records. Missing discounts were treated as zero.

## Findings

- **Strongest month:** 2025-11 with $72,310.71 in revenue.
- **Leading category:** Technology at 53.3% of revenue.
- **Leading region:** West with $305,356.38 in revenue.

## Revenue-based recommendations

- Review inventory and promotion timing around 2025-11, the strongest month by revenue in this sample.
- Protect availability for Technology, the leading category at 53.3% of sample revenue.
- Use West as a comparison point when investigating lower-revenue regions; the dataset does not explain the causes.
- The top ten customers contribute 13.4% of revenue. Review retention opportunities while broadening acquisition across segments.

## Generated files

- `sales_dashboard.png`: monthly, category, region, and product charts.
- `monthly_performance.csv`, `category_performance.csv`, `region_performance.csv`, `top_products.csv`, and `customer_performance.csv`: Pandas analysis outputs.
- `sql_*.csv`: matching SQLite query outputs, including joins across sales, product, and customer tables.
- `cleaned_sales.csv`: cleaned line-item data used in the analysis.
