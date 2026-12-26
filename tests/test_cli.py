import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from retail_sales_analytics.cli import build_parser
from retail_sales_analytics.pipeline import run_analysis


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class CommandLineTests(unittest.TestCase):
    def test_top_products_option_defaults_and_accepts_custom_count(self):
        parser = build_parser()

        self.assertEqual(parser.parse_args([]).top_products, 10)
        self.assertEqual(parser.parse_args(["--top-products", "4"]).top_products, 4)

    def test_top_products_option_rejects_zero(self):
        with redirect_stderr(StringIO()):
            with self.assertRaises(SystemExit):
                build_parser().parse_args(["--top-products", "0"])

    def test_pipeline_rejects_invalid_top_product_counts_before_reading(self):
        for count in (0, -1, True, 1.5, "2"):
            with self.subTest(count=count), self.assertRaisesRegex(ValueError, "positive integer"):
                run_analysis("missing.csv", "unused-output", top_product_count=count)

    def test_pipeline_writes_the_requested_number_of_top_products(self):
        input_path = PROJECT_ROOT / "data" / "raw" / "retail_sales.csv"
        with TemporaryDirectory() as directory:
            run_analysis(input_path, directory, top_product_count=3)
            products = pd.read_csv(Path(directory) / "top_products.csv")

        self.assertEqual(len(products), 3)


if __name__ == "__main__":
    unittest.main()
