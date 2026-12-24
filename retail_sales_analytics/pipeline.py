"""Run the end-to-end retail sales analysis."""

from pathlib import Path

from .analysis import (
    calculate_kpis,
    category_performance,
    customer_performance,
    monthly_performance,
    product_performance,
    region_performance,
    run_sql_analysis,
)
from .charts import save_dashboard
from .data import clean_sales, load_sales_csv
from .report import build_report, write_report


def run_analysis(
    input_path: str | Path,
    output_dir: str | Path,
    top_product_count: int = 10,
) -> dict[str, object]:
    if isinstance(top_product_count, bool) or not isinstance(top_product_count, int) or top_product_count < 1:
        raise ValueError("top_product_count must be a positive integer.")

    raw = load_sales_csv(input_path)
    sales = clean_sales(raw)
    if sales.empty:
        raise ValueError("No valid sales rows remain after cleaning.")

    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    kpis = calculate_kpis(sales)
    monthly = monthly_performance(sales)
    categories = category_performance(sales)
    regions = region_performance(sales)
    products = product_performance(sales, limit=top_product_count)
    customers = customer_performance(sales)
    sql_results = run_sql_analysis(sales)

    tables = {
        "cleaned_sales.csv": sales,
        "monthly_performance.csv": monthly,
        "category_performance.csv": categories,
        "region_performance.csv": regions,
        "top_products.csv": products,
        "customer_performance.csv": customers,
        "sql_monthly_performance.csv": sql_results["monthly"],
        "sql_category_performance.csv": sql_results["by_category"],
        "sql_region_performance.csv": sql_results["by_region"],
        "sql_top_customers.csv": sql_results["top_customers"],
    }
    for filename, table in tables.items():
        table.to_csv(output / filename, index=False)

    dashboard = save_dashboard(monthly, categories, regions, products, output / "sales_dashboard.png")
    report = build_report(
        kpis,
        monthly,
        categories,
        regions,
        customers,
        raw_rows=len(raw),
        cleaned_rows=len(sales),
    )
    report_path = write_report(report, output / "summary.md")
    return {
        "kpis": kpis,
        "raw_rows": len(raw),
        "cleaned_rows": len(sales),
        "dashboard": dashboard,
        "report": report_path,
        "outputs": [output / filename for filename in tables],
    }
