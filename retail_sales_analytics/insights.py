"""Revenue-focused observations for the generated analysis report."""

import pandas as pd


def build_recommendations(
    monthly: pd.DataFrame,
    categories: pd.DataFrame,
    regions: pd.DataFrame,
    customers: pd.DataFrame,
    total_revenue: float,
) -> list[str]:
    """Create cautious, descriptive next steps from observed revenue patterns."""
    if monthly.empty or categories.empty or regions.empty or customers.empty:
        return ["The dataset is too small to produce reliable recommendations."]

    best_month = monthly.loc[monthly["revenue"].idxmax()]
    best_category = categories.iloc[0]
    best_region = regions.iloc[0]
    top_ten_share = (
        float(customers.head(10)["revenue"].sum()) / total_revenue * 100
        if total_revenue
        else 0.0
    )
    return [
        (
            f"Review inventory and promotion timing around {best_month['order_month']}, "
            f"the strongest month by revenue in this sample."
        ),
        (
            f"Protect availability for {best_category['category']}, the leading category "
            f"at {best_category['revenue_share_pct']:.1f}% of sample revenue."
        ),
        (
            f"Use {best_region['region']} as a comparison point when investigating "
            "lower-revenue regions; the dataset does not explain the causes."
        ),
        (
            f"The top ten customers contribute {top_ten_share:.1f}% of revenue. "
            "Review retention opportunities while broadening acquisition across segments."
        ),
    ]