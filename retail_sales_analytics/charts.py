"""Save a compact four-panel sales dashboard."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd


def save_dashboard(
    monthly: pd.DataFrame,
    categories: pd.DataFrame,
    regions: pd.DataFrame,
    products: pd.DataFrame,
    output_path: str | Path,
) -> Path:
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="deep")
    figure, axes = plt.subplots(2, 2, figsize=(14, 9), constrained_layout=True)

    axes[0, 0].plot(monthly["order_month"], monthly["revenue"], marker="o", label="Monthly revenue")
    axes[0, 0].plot(
        monthly["order_month"],
        monthly["rolling_3_month_revenue"],
        linestyle="--",
        label="3-month average",
    )
    axes[0, 0].set_title("Revenue by month")
    axes[0, 0].set_ylabel("Revenue ($)")
    axes[0, 0].tick_params(axis="x", rotation=45)
    axes[0, 0].legend()

    sns.barplot(data=categories, x="revenue", y="category", ax=axes[0, 1], color="#4472C4")
    axes[0, 1].set_title("Revenue by category")
    axes[0, 1].set_xlabel("Revenue ($)")
    axes[0, 1].set_ylabel("")

    sns.barplot(data=regions, x="revenue", y="region", ax=axes[1, 0], color="#70AD47")
    axes[1, 0].set_title("Revenue by region")
    axes[1, 0].set_xlabel("Revenue ($)")
    axes[1, 0].set_ylabel("")

    sns.barplot(data=products, x="revenue", y="product_name", ax=axes[1, 1], color="#ED7D31")
    axes[1, 1].set_title("Top products by revenue")
    axes[1, 1].set_xlabel("Revenue ($)")
    axes[1, 1].set_ylabel("")

    figure.suptitle("Retail Sales Overview", fontsize=16, fontweight="bold")
    figure.savefig(destination, dpi=160, bbox_inches="tight")
    plt.close(figure)
    return destination