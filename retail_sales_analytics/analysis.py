"""Pandas, NumPy, and SQLite summaries for cleaned retail sales."""

import sqlite3
from contextlib import closing

import numpy as np
import pandas as pd


def calculate_kpis(sales: pd.DataFrame) -> dict[str, float | int]:
    """Return headline revenue, order, customer, and discount metrics."""
    if sales.empty:
        raise ValueError("Cannot calculate KPIs for an empty sales dataset.")

    revenue = float(sales["revenue"].sum())
    gross_sales = float(sales["gross_sales"].sum())
    order_count = int(sales["order_id"].nunique())
    discount_amount = gross_sales - revenue
    revenue_values = sales["revenue"].to_numpy(dtype=float)
    return {
        "total_revenue": revenue,
        "gross_sales": gross_sales,
        "discount_amount": discount_amount,
        "discount_rate_pct": (discount_amount / gross_sales * 100) if gross_sales else 0.0,
        "order_count": order_count,
        "customer_count": int(sales["customer_id"].nunique()),
        "units_sold": int(sales["quantity"].sum()),
        "average_order_value": revenue / order_count if order_count else 0.0,
        "average_line_revenue": float(np.mean(revenue_values)) if len(revenue_values) else 0.0,
        "p95_line_revenue": float(np.percentile(revenue_values, 95)) if len(revenue_values) else 0.0,
    }


def monthly_performance(sales: pd.DataFrame) -> pd.DataFrame:
    monthly = (
        sales.groupby("order_month", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            orders=("order_id", "nunique"),
            units=("quantity", "sum"),
        )
        .sort_values("order_month")
        .reset_index(drop=True)
    )
    monthly["rolling_3_month_revenue"] = monthly["revenue"].rolling(3, min_periods=1).mean()
    return monthly


def category_performance(sales: pd.DataFrame) -> pd.DataFrame:
    result = (
        sales.groupby("category", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            units=("quantity", "sum"),
            orders=("order_id", "nunique"),
        )
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    total = float(result["revenue"].sum())
    result["revenue_share_pct"] = result["revenue"] / total * 100 if total else 0.0
    return result


def region_performance(sales: pd.DataFrame) -> pd.DataFrame:
    return (
        sales.groupby("region", as_index=False)
        .agg(revenue=("revenue", "sum"), orders=("order_id", "nunique"), customers=("customer_id", "nunique"))
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )


def product_performance(sales: pd.DataFrame, limit: int = 10) -> pd.DataFrame:
    if not isinstance(limit, int) or isinstance(limit, bool) or limit < 1:
        raise ValueError("limit must be a positive integer.")
    return (
        sales.groupby(["product_id", "product_name", "category"], as_index=False)
        .agg(revenue=("revenue", "sum"), units=("quantity", "sum"), orders=("order_id", "nunique"))
        .sort_values("revenue", ascending=False)
        .head(limit)
        .reset_index(drop=True)
    )


def customer_performance(sales: pd.DataFrame) -> pd.DataFrame:
    result = (
        sales.groupby(["customer_id", "customer_segment"], as_index=False)
        .agg(revenue=("revenue", "sum"), orders=("order_id", "nunique"), last_order=("order_date", "max"))
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    result["average_order_value"] = result["revenue"] / result["orders"].replace(0, np.nan)
    return result


def run_sql_analysis(sales: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Run aggregation and join examples against an in-memory SQLite database."""
    with closing(sqlite3.connect(":memory:")) as connection, connection:
        sales.to_sql("sales", connection, index=False, if_exists="replace")
        sales[["product_id", "product_name", "category", "subcategory"]].drop_duplicates("product_id").to_sql(
            "products", connection, index=False, if_exists="replace"
        )
        sales[["customer_id", "customer_segment"]].drop_duplicates("customer_id").to_sql(
            "customers", connection, index=False, if_exists="replace"
        )

        monthly = pd.read_sql_query(
            """
            SELECT substr(order_date, 1, 7) AS order_month,
                   ROUND(SUM(revenue), 2) AS revenue,
                   COUNT(DISTINCT order_id) AS orders
            FROM sales
            GROUP BY order_month
            ORDER BY order_month
            """,
            connection,
        )
        by_category = pd.read_sql_query(
            """
            SELECT p.category,
                   ROUND(SUM(s.revenue), 2) AS revenue,
                   SUM(s.quantity) AS units,
                   COUNT(DISTINCT s.order_id) AS orders
            FROM sales AS s
            JOIN products AS p ON p.product_id = s.product_id
            GROUP BY p.category
            ORDER BY revenue DESC
            """,
            connection,
        )
        by_region = pd.read_sql_query(
            """
            SELECT s.region,
                   ROUND(SUM(s.revenue), 2) AS revenue,
                   COUNT(DISTINCT s.order_id) AS orders,
                   COUNT(DISTINCT c.customer_id) AS customers
            FROM sales AS s
            JOIN customers AS c ON c.customer_id = s.customer_id
            GROUP BY s.region
            ORDER BY revenue DESC
            """,
            connection,
        )
        top_customers = pd.read_sql_query(
            """
            SELECT c.customer_id, c.customer_segment,
                   ROUND(SUM(s.revenue), 2) AS revenue,
                   COUNT(DISTINCT s.order_id) AS orders
            FROM sales AS s
            JOIN customers AS c ON c.customer_id = s.customer_id
            GROUP BY c.customer_id, c.customer_segment
            ORDER BY revenue DESC
            LIMIT 10
            """,
            connection,
        )
    return {
        "monthly": monthly,
        "by_category": by_category,
        "by_region": by_region,
        "top_customers": top_customers,
    }
