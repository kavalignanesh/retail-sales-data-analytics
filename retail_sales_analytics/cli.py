"""Command line entry point."""

import argparse
from pathlib import Path

from .pipeline import run_analysis


def positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a positive integer") from error
    if number < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def build_parser() -> argparse.ArgumentParser:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Analyze retail sales CSV data and create a dashboard.")
    parser.add_argument(
        "--input",
        type=Path,
        default=root / "data" / "raw" / "retail_sales.csv",
        help="input CSV path (defaults to the included sample data)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=root / "reports",
        help="directory for charts, reports, and CSV summaries (default: reports)",
    )
    parser.add_argument(
        "--top-products",
        type=positive_int,
        default=10,
        help="number of products to include in the top-products CSV and chart (default: 10)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        result = run_analysis(args.input, args.output, top_product_count=args.top_products)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    kpis = result["kpis"]
    print("Retail sales analysis complete")
    print(f"Rows loaded: {result['raw_rows']:,}; rows retained: {result['cleaned_rows']:,}")
    print(f"Net revenue: ${kpis['total_revenue']:,.2f}")
    print(f"Orders: {kpis['order_count']:,}; customers: {kpis['customer_count']:,}")
    print(f"Dashboard: {result['dashboard']}")
    print(f"Report: {result['report']}")
    return 0
