"""Command line entry point."""

import argparse
from pathlib import Path

from .pipeline import run_analysis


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
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        result = run_analysis(args.input, args.output)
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