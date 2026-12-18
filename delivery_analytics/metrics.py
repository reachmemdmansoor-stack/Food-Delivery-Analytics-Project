"""Shared KPI definitions for the report and dashboard."""
import pandas as pd


def summarize(d):
    delivered = d[d.order_status.eq("Delivered")]
    known = delivered[delivered.final_amount.notna()]
    profit = delivered[delivered.estimated_profit.notna()]
    return {
        "orders": len(d),
        "delivered": len(delivered),
        "cancelled": int(d.order_status.eq("Cancelled").sum()),
        "cancel_rate": d.order_status.eq("Cancelled").mean() if len(d) else float("nan"),
        "revenue": known.final_amount.sum(min_count=1),
        "amount_coverage": len(known) / len(delivered) if len(delivered) else float("nan"),
        "aov": known.final_amount.mean(),
        "delivery_minutes": delivered.delivery_minutes.mean(),
        "delivery_rating": delivered.delivery_rating.mean(),
        "estimated_profit": profit.estimated_profit.sum(min_count=1),
        "margin": (profit.estimated_profit.sum() / profit.final_amount.sum()
                   if len(profit) and profit.final_amount.sum() else float("nan")),
    }


def group_performance(d, column):
    return d.groupby(column, dropna=False, observed=True).agg(
        orders=("order_id", "size"),
        cancelled=("order_status", lambda x: x.eq("Cancelled").sum()),
    ).assign(cancel_rate=lambda x: x.cancelled / x.orders).reset_index()


def revenue_by(d, column):
    delivered = d[d.order_status.eq("Delivered")]
    return delivered.groupby(column, dropna=False, observed=True).agg(
        known_orders=("final_amount", "count"),
        revenue=("final_amount", lambda x: x.sum(min_count=1)),
        estimated_profit=("estimated_profit", lambda x: x.sum(min_count=1)),
    ).reset_index()


def load_data(path):
    d = pd.read_csv(path)
    d["order_date"] = pd.to_datetime(d.order_date, errors="coerce")
    return d
