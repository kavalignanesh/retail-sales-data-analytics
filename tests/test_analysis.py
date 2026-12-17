import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from retail_sales_analytics.analysis import (
    calculate_kpis,
    category_performance,
    monthly_performance,
    product_performance,
    region_performance,
    run_sql_analysis,
)
from retail_sales_analytics.data import clean_sales, load_sales_csv


def raw_sales() -> pd.DataFrame:
    rows = [
        {
            "line_id": 1, "order_id": "O-1", "order_date": "2025-01-05",
            "customer_id": "C-1", "customer_segment": "Consumer", "region": "West",
            "state": "California", "product_id": "P-1", "product_name": "Keyboard",
            "category": "Technology", "subcategory": "Accessories", "quantity": 2,
            "unit_price": 50.0, "discount": 0.10,
        },
        {
            "line_id": 2, "order_id": "O-1", "order_date": "2025-01-05",
            "customer_id": "C-1", "customer_segment": "Consumer", "region": "West",
            "state": "California", "product_id": "P-2", "product_name": "Paper",
            "category": "Office Supplies", "subcategory": "Paper", "quantity": 1,
            "unit_price": 20.0, "discount": np.nan,
        },
        {
            "line_id": 3, "order_id": "O-2", "order_date": "2025-02-10",
            "customer_id": "C-2", "customer_segment": "Corporate", "region": "East",
            "state": "New York", "product_id": "P-3", "product_name": "Chair",
            "category": "Furniture", "subcategory": "Chairs", "quantity": 1,
            "unit_price": 50.0, "discount": 0.0,
        },
        {
            "line_id": 4, "order_id": "O-BAD-DATE", "order_date": "not-a-date",
            "customer_id": "C-3", "customer_segment": "Consumer", "region": "West",
            "state": "California", "product_id": "P-4", "product_name": "Lamp",
            "category": "Furniture", "subcategory": "Lamps", "quantity": 1,
            "unit_price": 30.0, "discount": 0.0,
        },
        {
            "line_id": 5, "order_id": "O-BAD-QUANTITY", "order_date": "2025-01-06",
            "customer_id": "C-3", "customer_segment": "Consumer", "region": "West",
            "state": "California", "product_id": "P-4", "product_name": "Lamp",
            "category": "Furniture", "subcategory": "Lamps", "quantity": -1,
            "unit_price": 30.0, "discount": 0.0,
        },
        {
            "line_id": 6, "order_id": "O-BAD-DISCOUNT", "order_date": "2025-01-07",
            "customer_id": "C-3", "customer_segment": "Consumer", "region": "West",
            "state": "California", "product_id": "P-4", "product_name": "Lamp",
            "category": "Furniture", "subcategory": "Lamps", "quantity": 1,
            "unit_price": 30.0, "discount": 1.1,
        },
        {
            "line_id": 7, "order_id": "O-MISSING-PRODUCT", "order_date": "2025-01-08",
            "customer_id": "C-3", "customer_segment": "Consumer", "region": "West",
            "state": "California", "product_id": None, "product_name": "Unknown",
            "category": "Furniture", "subcategory": "Lamps", "quantity": 1,
            "unit_price": 30.0, "discount": 0.0,
        },
    ]
    rows.append(rows[0].copy())
    return pd.DataFrame(rows)


class SalesCleaningTests(unittest.TestCase):
    def test_removes_duplicate_and_invalid_rows_and_fills_missing_discount(self):
        cleaned = clean_sales(raw_sales())
        self.assertEqual(len(cleaned), 3)
        self.assertEqual(cleaned["line_id"].tolist(), [1, 2, 3])
        self.assertEqual(float(cleaned.loc[cleaned["line_id"] == 2, "discount"].iloc[0]), 0.0)
        self.assertAlmostEqual(float(cleaned["revenue"].sum()), 160.0)

    def test_loads_utf8_bom_csv_without_renaming_first_column(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "sales.csv"
            raw_sales().to_csv(path, index=False, encoding="utf-8-sig")
            cleaned = clean_sales(load_sales_csv(path))

        self.assertEqual(cleaned["line_id"].tolist(), [1, 2, 3])

    def test_removes_infinite_quantity_and_unit_price(self):
        raw = raw_sales()
        infinite_quantity = raw.iloc[[0]].copy()
        infinite_quantity["line_id"] = 8
        infinite_quantity["order_id"] = "O-INF-QUANTITY"
        infinite_quantity["quantity"] = np.inf
        infinite_price = raw.iloc[[1]].copy()
        infinite_price["line_id"] = 9
        infinite_price["order_id"] = "O-INF-PRICE"
        infinite_price["unit_price"] = np.inf
        raw = pd.concat([raw, infinite_quantity, infinite_price], ignore_index=True)

        cleaned = clean_sales(raw)

        self.assertNotIn(8, cleaned["line_id"].tolist())
        self.assertNotIn(9, cleaned["line_id"].tolist())

    def test_rejects_missing_required_columns(self):
        with self.assertRaisesRegex(ValueError, "Missing required columns"):
            clean_sales(pd.DataFrame({"order_id": ["O-1"]}))

    def test_rejects_empty_dataset(self):
        with self.assertRaisesRegex(ValueError, "no rows"):
            clean_sales(pd.DataFrame())


class SalesAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.sales = clean_sales(raw_sales())

    def test_kpis_use_distinct_orders_and_customers(self):
        kpis = calculate_kpis(self.sales)
        self.assertEqual(kpis["order_count"], 2)
        self.assertEqual(kpis["customer_count"], 2)
        self.assertEqual(kpis["units_sold"], 4)
        self.assertAlmostEqual(kpis["total_revenue"], 160.0)
        self.assertAlmostEqual(kpis["gross_sales"], 170.0)
        self.assertAlmostEqual(kpis["average_order_value"], 80.0)

    def test_monthly_and_category_summaries_are_sorted(self):
        monthly = monthly_performance(self.sales)
        categories = category_performance(self.sales)
        self.assertEqual(monthly["order_month"].tolist(), ["2025-01", "2025-02"])
        self.assertEqual(categories.iloc[0]["category"], "Technology")
        self.assertAlmostEqual(float(categories["revenue_share_pct"].sum()), 100.0)

    def test_sql_join_outputs_match_pandas_totals(self):
        sql = run_sql_analysis(self.sales)
        region_summary = region_performance(self.sales)
        self.assertAlmostEqual(float(sql["by_category"]["revenue"].sum()), 160.0, places=2)
        self.assertEqual(set(sql["by_region"]["region"]), set(region_summary["region"]))
        self.assertAlmostEqual(float(sql["monthly"]["revenue"].sum()), 160.0, places=2)
        self.assertEqual(len(sql["top_customers"]), 2)

    def test_product_limit_must_be_a_positive_integer(self):
        for limit in (0, -1, 1.5, True):
            with self.subTest(limit=limit):
                with self.assertRaisesRegex(ValueError, "positive integer"):
                    product_performance(self.sales, limit=limit)


if __name__ == "__main__":
    unittest.main()
