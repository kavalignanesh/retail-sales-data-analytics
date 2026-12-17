# Retail Sales Data Analytics

A reproducible retail analytics project that cleans line-item data, explores sales with Pandas and NumPy, runs aggregation and join queries in SQLite, and produces a visual dashboard with revenue-based recommendations.

The included data is fictional and generated with a fixed random seed. It is suitable for demonstrating the analysis workflow, not for making claims about a real business.

## Features

- Cleans duplicate and invalid sales rows and documents the cleaning rules.
- Calculates revenue, order, customer, unit, and discount KPIs.
- Analyzes monthly trends, product categories, regions, and customers.
- Runs SQL aggregations and joins across sales, products, and customer tables.
- Creates a four-panel dashboard and a Markdown summary report.
- Includes tests for cleaning, KPI calculations, and SQL results.

## Requirements

- Python 3.10 or newer
- NumPy, Pandas, Matplotlib, and Seaborn
- SQLite, included with Python

Install dependencies if needed:

```powershell
python -m pip install -r requirements.txt
```

## Run the analysis

Generate a fresh sample CSV:

```powershell
python scripts/generate_sample_data.py
```

Run the analysis with the included sample data:

```powershell
python main.py
```

Use a different CSV and output folder:

```powershell
python main.py --input path\to\sales.csv --output reports --top-products 5
```

`--top-products` controls the number of products shown in the top-products CSV and dashboard; it defaults to 10 and must be positive. The script writes cleaned data, CSV summaries, `reports/sales_dashboard.png`, and `reports/summary.md`.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## Input data columns

The input CSV must contain these columns:

`line_id`, `order_id`, `order_date`, `customer_id`, `customer_segment`, `region`, `state`, `product_id`, `product_name`, `category`, `subcategory`, `quantity`, `unit_price`, and `discount`.

Rows with missing identifiers, invalid dates, non-positive quantities or prices, or discounts outside `[0, 1)` are removed. Duplicate `line_id` values keep the first row. Missing discounts are treated as zero.

## Business assumptions

- Revenue is `quantity × unit_price × (1 − discount)`.
- The sample contains sales only. Returns, shipping, taxes, product costs, and profit are not modeled.
- Recommendations describe revenue patterns in the sample and should not be read as causal findings.
