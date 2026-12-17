"""Generate a deterministic, fictional retail sales dataset for demonstrations."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "raw" / "retail_sales.csv"


def build_sample_data(seed: int = 2026, order_count: int = 650) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    customer_ids = [f"C{number:04d}" for number in range(1, 181)]
    segments = ("Consumer", "Corporate", "Home Office")
    segment_by_customer = {
        customer_id: rng.choice(segments, p=(0.56, 0.27, 0.17))
        for customer_id in customer_ids
    }
    regions = ("West", "East", "Central", "South")
    states_by_region = {
        "West": ("California", "Washington", "Oregon", "Nevada"),
        "East": ("New York", "Massachusetts", "New Jersey", "Virginia"),
        "Central": ("Illinois", "Minnesota", "Colorado", "Missouri"),
        "South": ("Texas", "Florida", "Georgia", "North Carolina"),
    }
    categories = {
        "Furniture": ("Chairs", "Desks", "Storage", "Tables"),
        "Office Supplies": ("Binders", "Paper", "Labels", "Art Supplies"),
        "Technology": ("Phones", "Accessories", "Printers", "Copiers"),
    }
    price_ranges = {
        "Furniture": (35.0, 420.0),
        "Office Supplies": (3.0, 95.0),
        "Technology": (18.0, 680.0),
    }

    products: list[dict[str, object]] = []
    product_number = 1
    for category, subcategories in categories.items():
        low, high = price_ranges[category]
        for subcategory in subcategories:
            for index in range(1, 6):
                products.append(
                    {
                        "product_id": f"P{product_number:03d}",
                        "product_name": f"{subcategory} Model {index:02d}",
                        "category": category,
                        "subcategory": subcategory,
                        "base_price": float(rng.uniform(low, high)),
                    }
                )
                product_number += 1

    calendar = pd.date_range("2024-01-01", "2025-12-31", freq="D")
    day_weights = np.array([1.45 if day.month in (11, 12) else 1.0 for day in calendar], dtype=float)
    day_weights /= day_weights.sum()
    order_dates = rng.choice(calendar.to_numpy(), size=order_count, p=day_weights)
    records: list[dict[str, object]] = []
    line_id = 1
    for order_index in range(order_count):
        order_id = f"ORD-{10000 + order_index}"
        customer_id = str(rng.choice(customer_ids))
        region = str(rng.choice(regions))
        state = str(rng.choice(states_by_region[region]))
        item_count = int(rng.integers(1, 5))
        for _ in range(item_count):
            product = products[int(rng.integers(0, len(products)))]
            quantity = int(rng.integers(1, 7))
            unit_price = max(1.0, float(product["base_price"]) * float(rng.normal(1.0, 0.07)))
            discount = float(rng.choice((0.0, 0.05, 0.10, 0.15, 0.20), p=(0.24, 0.30, 0.24, 0.16, 0.06)))
            records.append(
                {
                    "line_id": line_id,
                    "order_id": order_id,
                    "order_date": pd.Timestamp(order_dates[order_index]).strftime("%Y-%m-%d"),
                    "customer_id": customer_id,
                    "customer_segment": segment_by_customer[customer_id],
                    "region": region,
                    "state": state,
                    "product_id": product["product_id"],
                    "product_name": product["product_name"],
                    "category": product["category"],
                    "subcategory": product["subcategory"],
                    "quantity": quantity,
                    "unit_price": round(unit_price, 2),
                    "discount": discount,
                }
            )
            line_id += 1

    data = pd.DataFrame(records)
    # Add a few realistic quality issues so the cleaning step is demonstrable.
    data = pd.concat((data, data.iloc[[3]]), ignore_index=True)
    invalid_date = data.iloc[0].copy()
    invalid_date["line_id"] = line_id
    invalid_date["order_id"] = "ORD-BAD-DATE"
    invalid_date["order_date"] = "not-a-date"
    line_id += 1
    bad_quantity = data.iloc[1].copy()
    bad_quantity["line_id"] = line_id
    bad_quantity["order_id"] = "ORD-BAD-QUANTITY"
    bad_quantity["quantity"] = -2
    line_id += 1
    bad_discount = data.iloc[2].copy()
    bad_discount["line_id"] = line_id
    bad_discount["order_id"] = "ORD-BAD-DISCOUNT"
    bad_discount["discount"] = 1.2
    line_id += 1
    missing_discount = data.iloc[4].copy()
    missing_discount["line_id"] = line_id
    missing_discount["order_id"] = "ORD-MISSING-DISCOUNT"
    missing_discount["discount"] = np.nan
    data = pd.concat(
        (data, pd.DataFrame((invalid_date, bad_quantity, bad_discount, missing_discount))),
        ignore_index=True,
    )
    return data


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    sample = build_sample_data()
    sample.to_csv(OUTPUT, index=False)
    print(f"Generated {len(sample):,} raw line items at {OUTPUT}")


if __name__ == "__main__":
    main()