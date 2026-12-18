"""Generate a reproducible Markdown business report."""
from .pipeline import OUTPUT
from .metrics import load_data, summarize, group_performance, revenue_by


def table(frame):
    def fmt(v):
        if v is None or str(v) in ("nan", "<NA>", "NaT"):
            return "Unknown"
        if isinstance(v, float):
            return f"{v:,.2f}"
        return str(v).replace("|", "/")
    rows = ["| " + " | ".join(map(str, frame.columns)) + " |",
            "| " + " | ".join(["---"] * len(frame.columns)) + " |"]
    rows.extend("| " + " | ".join(map(fmt, row)) + " |"
                for row in frame.itertuples(index=False, name=None))
    return "\n".join(rows)


def main():
    d = load_data(OUTPUT / "analytics.csv")
    s = summarize(d)
    d["month"] = d.order_date.dt.strftime("%Y-%m")
    d["discount_band"] = "Unknown"
    valid = d.order_value.gt(0) & d.discount.notna()
    ratio = d.discount / d.order_value
    d.loc[valid & ratio.eq(0), "discount_band"] = "None"
    d.loc[valid & ratio.gt(0) & ratio.lt(.1), "discount_band"] = "Under 10%"
    d.loc[valid & ratio.ge(.1) & ratio.lt(.2), "discount_band"] = "10–under 20%"
    d.loc[valid & ratio.ge(.2), "discount_band"] = "20% or more"
    delivered = d[d.order_status.eq("Delivered")]
    discounts = delivered.groupby("discount_band").agg(
        orders=("order_id", "size"), mean_estimated_profit=("estimated_profit", "mean"),
        mean_margin_ratio=("margin_ratio", "mean")).reset_index()
    city = revenue_by(d, "city").sort_values("revenue", ascending=False)
    cuisine = revenue_by(d, "cuisine").sort_values("revenue", ascending=False)
    distance = d[d.order_status.eq("Delivered")].copy()
    import pandas as pd
    distance["distance_band"] = pd.cut(distance.distance_km, [0, 2, 5, 10, 20, 100],
        include_lowest=True).astype("string")
    distance_table = distance.groupby("distance_band", dropna=False).agg(
        orders=("order_id", "size"), mean_minutes=("delivery_minutes", "mean"),
        mean_rating=("delivery_rating", "mean")).reset_index()
    reasons = d[d.order_status.eq("Cancelled")].cancellation_reason.fillna("Unknown").value_counts()
    reasons = reasons.rename_axis("reason").reset_index(name="orders")
    perf = group_performance(d, "restaurant_id")
    perf = perf[perf.orders.ge(50)].sort_values("cancel_rate", ascending=False).head(10)
    rating = d[d.order_status.eq("Delivered")].groupby("restaurant_id").agg(
        ratings=("restaurant_rating", "count"), mean_rating=("restaurant_rating", "mean")).reset_index()
    rating = rating[rating.ratings.ge(50)].sort_values("mean_rating", ascending=False).head(10)
    spend = delivered.groupby("customer_id").final_amount.agg(["count", "sum"]).reset_index()
    spend = spend[spend["count"].gt(0)].sort_values("sum", ascending=False).head(10)
    rating_time = delivered.groupby("delivery_category", dropna=False).agg(
        observations=("delivery_rating", "count"), mean_rating=("delivery_rating", "mean"),
        mean_minutes=("delivery_minutes", "mean")).reset_index()
    coverage = delivered.groupby("city", dropna=False).agg(
        delivered=("order_id", "size"), known_amounts=("final_amount", "count")).reset_index()
    coverage["coverage_pct"] = 100 * coverage.known_amounts / coverage.delivered
    distance_corr = delivered[["distance_km", "delivery_minutes"]].corr().iloc[0, 1]
    sections = [
        "# Online food delivery business analysis",
        f"## Executive summary\n\nThe dataset contains {s['orders']:,} orders, including "
        f"{s['cancelled']:,} cancellations ({s['cancel_rate']:.2%}). Recorded or reconstructed "
        f"delivered revenue is {s['revenue']:,.2f} in source currency units. "
        f"Amount coverage is {s['amount_coverage']:.2%} of delivered orders. "
        f"Average known order value after discount is {s['aov']:,.2f}.",
        f"Average recorded delivery time is {s['delivery_minutes']:.1f} minutes. "
        f"Average delivery rating is {s['delivery_rating']:.2f}/5. "
        f"Estimated profit is {s['estimated_profit']:,.2f}, with a revenue-weighted "
        f"margin of {s['margin']:.2%} on the same known-amount subset.",
        "## Monthly revenue\n\n" + table(revenue_by(d, "month").sort_values("month")),
        "## Revenue by city\n\n" + table(city),
        "## Revenue by cuisine\n\n" + table(cuisine),
        "## Delivery distance and time\n\n" + table(distance_table),
        f"Distance and delivery time have a Pearson correlation of {distance_corr:.3f} "
        "among delivered orders with both observations.",
        "### Delivery time and rating\n\n" + table(rating_time),
        "## Discounts and estimated profit\n\n" + table(discounts),
        "## Cancellation reasons\n\n" + table(reasons),
        "## Highest restaurant cancellation rates\n\nMinimum 50 orders per source restaurant ID. "
        "Source IDs have conflicting names and cuisines, so investigate identity before taking action.\n\n" + table(perf),
        "## Highest restaurant ratings\n\nMinimum 50 valid delivered ratings per source restaurant ID.\n\n" + table(rating),
        "## Customer and demand patterns\n\n### Age groups\n\n" + table(revenue_by(d, "age_group")),
        "### Top customers by known spend\n\n" + table(spend),
        "### Day type\n\n" + table(group_performance(d, "day_type")),
        "### Peak flag\n\n" + table(group_performance(d, "peak_hour")),
        "### Payment mode\n\n" + table(group_performance(d, "payment_mode")),
        "## Delivered amount coverage by city\n\n" + table(coverage),
        "## Decisions and limitations\n\n"
        f"Start a cancellation review in the highest-rate restaurant IDs shown above. "
        f"Validate identity and reason capture first. The largest recorded city revenue group is "
        f"{city.iloc[0]['city'] if isinstance(city.iloc[0]['city'], str) else 'Unknown'}. "
        "Compare amount coverage by city before allocating marketing spend. "
        "Use the distance table to test dispatch changes with a controlled pilot. "
        "Discount comparisons are descriptive and cannot establish causal impact. "
        "Missing values may be nonrandom. Revenue excludes cancelled orders and unknown amounts. "
        "Profit is estimated as final amount times the supplied margin ratio. "
        "No usable order hour is available, so peak analysis uses the supplied flag."
    ]
    (OUTPUT / "business_report.md").write_text("\n\n".join(sections) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
