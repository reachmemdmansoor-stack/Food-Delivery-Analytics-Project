"""Interactive business dashboard. Run with streamlit run delivery_analytics/dashboard.py."""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from delivery_analytics.metrics import load_data, summarize, group_performance, revenue_by
from delivery_analytics.pipeline import OUTPUT

st.set_page_config(page_title="Food Delivery Analytics", layout="wide")


@st.cache_data
def get_data(path, modified):
    return load_data(path)


path = OUTPUT / "analytics.csv"
if not path.exists():
    st.error("Build the dataset first with python -m delivery_analytics.pipeline.")
    st.stop()
d = get_data(str(path), path.stat().st_mtime)
st.title("Online Food Delivery")
st.caption("Business performance · Recorded and reconstructed amounts")
st.sidebar.header("Filters")
for col in ["city", "cuisine", "order_status"]:
    d[col] = d[col].fillna("Unknown")
    values = sorted(d[col].unique())
    selected = st.sidebar.multiselect(col.replace("_", " ").title(), values, default=values)
    d = d[d[col].isin(selected)]
if d.empty:
    st.info("No orders match the selected filters.")
    st.stop()
dates = d.order_date.dropna()
if len(dates):
    start, end = dates.min().date(), dates.max().date()
    selected_dates = st.sidebar.date_input("Order date", value=(start, end), min_value=start, max_value=end)
    if len(selected_dates) == 2:
        a, b = selected_dates
        include_unknown = st.sidebar.checkbox("Include unknown dates", value=True)
        mask = d.order_date.between(pd.Timestamp(a), pd.Timestamp(b))
        d = d[mask | (d.order_date.isna() & include_unknown)]
if d.empty:
    st.info("No orders match the selected dates.")
    st.stop()
s = summarize(d)


def number(value, digits=0):
    return "—" if pd.isna(value) else f"{value:,.{digits}f}"


def percent(value):
    return "—" if pd.isna(value) else f"{value:.1%}"


top = st.columns(4)
for col, label, value in zip(top, ["Total orders", "Revenue", "Average order value", "Cancellation rate"],
                             [number(s["orders"]), number(s["revenue"], 2), number(s["aov"], 2),
                              percent(s["cancel_rate"])]):
    col.metric(label, value)
bottom = st.columns(3)
for col, label, value in zip(bottom, ["Delivery time (min)", "Delivery rating", "Estimated margin"],
                             [number(s["delivery_minutes"], 1), number(s["delivery_rating"], 2),
                              percent(s["margin"])]):
    col.metric(label, value)
st.caption(f"Amount coverage: {percent(s['amount_coverage'])} of delivered orders. "
           f"Estimated profit: {number(s['estimated_profit'], 2)}. "
           "Revenue excludes cancellations and unknown amounts. Currency is unspecified.")

overview, customers, delivery, restaurants = st.tabs(["Overview", "Customers & demand",
                                                      "Delivery", "Restaurants"])
with overview:
    monthly = d.assign(month=d.order_date.dt.strftime("%Y-%m")).dropna(subset=["month"])
    monthly = revenue_by(monthly, "month").set_index("month")
    st.subheader("Monthly revenue")
    if not monthly.empty:
        st.line_chart(monthly[["revenue"]])
    left, right = st.columns(2)
    with left:
        st.subheader("Revenue by city")
        city = revenue_by(d, "city").set_index("city")
        st.bar_chart(city[["revenue"]])
    with right:
        st.subheader("Revenue by cuisine")
        cuisine = revenue_by(d, "cuisine").set_index("cuisine")
        st.bar_chart(cuisine[["revenue"]])
    st.dataframe(city, use_container_width=True)
with customers:
    st.subheader("Demand by day type")
    st.bar_chart(group_performance(d, "day_type").set_index("day_type")[["orders"]])
    st.subheader("Orders by age group")
    st.bar_chart(group_performance(d, "age_group").set_index("age_group")[["orders"]])
    st.subheader("Payment preferences")
    st.dataframe(group_performance(d, "payment_mode").sort_values("orders", ascending=False),
                 use_container_width=True)
    st.subheader("Top customers by known spend")
    spend = d[d.order_status.eq("Delivered")].groupby("customer_id").final_amount.sum(min_count=1)
    st.dataframe(spend.dropna().sort_values(ascending=False).head(10).rename("spend"))
    st.subheader("Peak demand flag")
    st.dataframe(group_performance(d, "peak_hour"), use_container_width=True)
with delivery:
    st.subheader("Delivery time by city")
    times = d[d.order_status.eq("Delivered")].groupby("city").delivery_minutes.agg(["count", "mean"])
    st.bar_chart(times[["mean"]])
    st.dataframe(times, use_container_width=True)
    st.subheader("Distance and delivery time")
    pairs = d[d.order_status.eq("Delivered")][["distance_km", "delivery_minutes"]].dropna()
    st.scatter_chart(pairs.sample(min(5000, len(pairs)), random_state=42),
                     x="distance_km", y="delivery_minutes")
    st.caption("Scatter plot uses up to 5,000 recorded pairs.")
    st.subheader("Cancellation reasons")
    st.dataframe(d[d.order_status.eq("Cancelled")].cancellation_reason.fillna("Unknown")
                 .value_counts().rename("orders"))
with restaurants:
    st.caption("Source restaurant IDs have conflicting names and cuisines. Validate identities before acting.")
    perf = group_performance(d, "restaurant_id")
    minimum = st.number_input("Minimum orders", min_value=1, value=50)
    st.subheader("Highest cancellation rates")
    st.dataframe(perf[perf.orders.ge(minimum)].sort_values("cancel_rate", ascending=False).head(20),
                 use_container_width=True)
    st.subheader("Highest restaurant ratings")
    ratings = d[d.order_status.eq("Delivered")].groupby("restaurant_id").restaurant_rating.agg(["count", "mean"])
    st.dataframe(ratings[ratings["count"].ge(minimum)].sort_values("mean", ascending=False).head(20),
                 use_container_width=True)
