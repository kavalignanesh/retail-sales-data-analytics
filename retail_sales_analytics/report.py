"""Markdown executive summary helpers."""

from pathlib import Path

import pandas as pd

from .insights import build_recommendations


def _money(value: float) -> str:
    return f"${value:,.2f}"


def build_report(
    kpis: dict[str, float | int],
    monthly: pd.DataFrame,
    categories: pd.DataFrame,
    regions: pd.DataFrame,
    customers: pd.DataFrame,
    raw_rows: int,
    cleaned_rows: int,
) -> str:
    recommendations = build_recommendations(
        monthly, categories, regions, customers, float(kpis["total_revenue"])
    )
    best_month = monthly.loc[monthly["revenue"].idxmax()]
    top_category = categories.iloc[0]
    top_region = regions.iloc[0]
    lines = [
        "# Retail Sales Analysis",
        "",
        "> This report uses a reproducible fictional sample dataset. Revenue is sales after discounts; product costs, returns, and profit are not modeled.",
        "",
        "## Executive summary",
        "",
        f"- **Net revenue:** {_money(float(kpis['total_revenue']))}",
        f"- **Gross sales before discounts:** {_money(float(kpis['gross_sales']))}",
        f"- **Orders:** {int(kpis['order_count']):,}",
        f"- **Customers:** {int(kpis['customer_count']):,}",
        f"- **Units sold:** {int(kpis['units_sold']):,}",
        f"- **Average order value:** {_money(float(kpis['average_order_value']))}",
        f"- **Discount rate:** {float(kpis['discount_rate_pct']):.1f}% of gross sales",
        "",
        "## Data quality",
        "",
        f"Loaded {raw_rows:,} raw rows and retained {cleaned_rows:,} after removing duplicates and invalid records. Missing discounts were treated as zero.",
        "",
        "## Findings",
        "",
        f"- **Strongest month:** {best_month['order_month']} with {_money(float(best_month['revenue']))} in revenue.",
        f"- **Leading category:** {top_category['category']} at {top_category['revenue_share_pct']:.1f}% of revenue.",
        f"- **Leading region:** {top_region['region']} with {_money(float(top_region['revenue']))} in revenue.",
        "",
        "## Revenue-based recommendations",
        "",
    ]
    lines.extend(f"- {recommendation}" for recommendation in recommendations)
    lines.extend(
        [
            "",
            "## Generated files",
            "",
            "- `sales_dashboard.png`: monthly, category, region, and product charts.",
            "- `monthly_performance.csv`, `category_performance.csv`, `region_performance.csv`, `top_products.csv`, and `customer_performance.csv`: Pandas analysis outputs.",
            "- `sql_*.csv`: matching SQLite query outputs, including joins across sales, product, and customer tables.",
            "- `cleaned_sales.csv`: cleaned line-item data used in the analysis.",
            "",
        ]
    )
    return "\n".join(lines)


def write_report(report: str, path: str | Path) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(report, encoding="utf-8")
    return destination