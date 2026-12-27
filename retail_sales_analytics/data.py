"""Loading and cleaning retail sales line-item data."""

from pathlib import Path

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = {
    "line_id",
    "order_id",
    "order_date",
    "customer_id",
    "customer_segment",
    "region",
    "state",
    "product_id",
    "product_name",
    "category",
    "subcategory",
    "quantity",
    "unit_price",
    "discount",
}


def load_sales_csv(path: str | Path) -> pd.DataFrame:
    """Load a CSV file, raising a clear error when the path is missing."""
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(f"Sales CSV not found: {source}")
    return pd.read_csv(source, encoding="utf-8-sig")


def clean_sales(raw: pd.DataFrame) -> pd.DataFrame:
    """Normalize fields, remove unusable rows, and calculate line revenue.

    Missing discounts are treated as zero. Rows with invalid dates, missing
    identifiers, non-positive quantities/prices, or discounts outside [0, 1)
    are excluded. Duplicate ``line_id`` values keep their first occurrence.
    """
    if raw.empty:
        raise ValueError("The input dataset has no rows.")

    sales = raw.copy()
    sales.columns = [str(column).strip().lower().replace(" ", "_") for column in sales.columns]
    if len(set(sales.columns)) != len(sales.columns):
        raise ValueError("The input dataset has duplicate column names after normalization.")

    missing = sorted(REQUIRED_COLUMNS.difference(sales.columns))
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    sales["order_date"] = pd.to_datetime(sales["order_date"], errors="coerce")
    discount_input = sales["discount"]
    missing_discount = discount_input.isna() | discount_input.astype("string").str.strip().eq("").fillna(False)
    for column in ("quantity", "unit_price", "discount"):
        sales[column] = pd.to_numeric(sales[column], errors="coerce")

    text_columns = (
        "order_id",
        "customer_id",
        "customer_segment",
        "region",
        "state",
        "product_id",
        "product_name",
        "category",
        "subcategory",
    )
    for column in text_columns:
        sales[column] = sales[column].astype("string").str.strip()
        sales[column] = sales[column].replace("", pd.NA)

    sales["discount"] = sales["discount"].mask(missing_discount, 0.0)
    sales["customer_segment"] = sales["customer_segment"].fillna("Unknown")
    sales["state"] = sales["state"].fillna("Unknown")

    sales = sales.dropna(
        subset=[
            "line_id",
            "order_id",
            "order_date",
            "customer_id",
            "region",
            "product_id",
            "product_name",
            "category",
            "subcategory",
            "quantity",
            "unit_price",
            "discount",
        ]
    )
    sales = sales.drop_duplicates(subset=["line_id"], keep="first")
    valid_values = (
        sales["quantity"].gt(0)
        & sales["unit_price"].gt(0)
        & np.isfinite(sales["quantity"])
        & np.isfinite(sales["unit_price"])
        & sales["discount"].ge(0)
        & sales["discount"].lt(1)
    )
    sales = sales.loc[valid_values].copy()

    sales["gross_sales"] = sales["quantity"] * sales["unit_price"]
    sales["revenue"] = sales["gross_sales"] * (1 - sales["discount"])
    sales["order_month"] = sales["order_date"].dt.to_period("M").astype(str)
    return sales.sort_values(["order_date", "order_id", "line_id"]).reset_index(drop=True)
