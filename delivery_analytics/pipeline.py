"""Build analytical CSV and a relational database from the supplied CSV."""
import argparse
import hashlib
import json
import sqlite3
from contextlib import closing
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "food_delivery_feature_engineered cleaned.csv"
OUTPUT = HERE / "output"


def profile_id(values):
    normalized = [None if pd.isna(v) else v for v in values]
    return hashlib.sha256(json.dumps(normalized, ensure_ascii=False).encode()).hexdigest()


def prepare(path):
    raw = pd.read_csv(path)
    required = {"Order_ID", "Customer_ID", "Restaurant_ID", "Order_Status", "Order_Date",
                "Order_Value", "Discount_Applied", "Final_Amount", "Profit_Margin"}
    if not required.issubset(raw.columns):
        raise ValueError(f"Missing columns: {sorted(required - set(raw.columns))}")
    audit = {"source_rows": len(raw), "source_columns": len(raw.columns)}
    raw = raw.drop_duplicates().copy()
    audit["identical_rows_removed"] = audit["source_rows"] - len(raw)
    d = raw.rename(columns={
        "Order_ID": "order_id", "Customer_ID": "customer_id", "Customer_Age": "age",
        "Customer_Gender": "gender", "Restaurant_ID": "restaurant_id",
        "Restaurant_Name": "restaurant_name", "Cuisine_Type": "cuisine", "City": "city",
        "Area": "area", "Order_Date": "order_date", "Peak_Hour": "peak_hour",
        "Payment_Mode": "payment_mode", "Order_Status": "order_status",
        "Cancellation_Reason": "cancellation_reason", "Order_Value": "order_value",
        "Discount_Applied": "discount", "Final_Amount": "final_amount",
        "Profit_Margin": "margin_ratio", "Delivery_Partner_ID": "partner_id",
        "Distance_km": "distance_km", "Delivery_Time_Min": "delivery_minutes",
        "Delivery_Rating": "delivery_rating", "Restaurant_Rating": "restaurant_rating",
    })
    d = d[["order_id", "customer_id", "age", "gender", "restaurant_id",
           "restaurant_name", "cuisine", "city", "area", "order_date", "peak_hour",
           "payment_mode", "order_status", "cancellation_reason", "order_value",
           "discount", "final_amount", "margin_ratio", "partner_id", "distance_km",
           "delivery_minutes", "delivery_rating", "restaurant_rating"]].copy()
    for col in ["order_id", "customer_id", "restaurant_id"]:
        d[col] = d[col].astype("string").str.strip()
        if d[col].isna().any() or d[col].eq("").any():
            raise ValueError(f"Missing {col}; resolve identifiers before loading")
    if d.order_id.duplicated().any():
        raise ValueError("Conflicting duplicate order IDs")
    for col in ["gender", "restaurant_name", "cuisine", "city", "area", "payment_mode",
                "order_status", "cancellation_reason"]:
        d[col] = d[col].astype("string").str.strip().replace("", pd.NA)
    d["order_status"] = d.order_status.str.title()
    if not d.order_status.isin(["Delivered", "Cancelled"]).all():
        raise ValueError("Unexpected order status")
    for col in ["age", "order_value", "discount", "final_amount", "margin_ratio",
                "distance_km", "delivery_minutes", "delivery_rating", "restaurant_rating"]:
        d[col] = pd.to_numeric(d[col], errors="coerce")
    d["order_date"] = pd.to_datetime(d.order_date, errors="coerce").dt.strftime("%Y-%m-%d")
    d["peak_hour"] = d.peak_hour.astype("string").str.lower().map(
        {"true": 1, "false": 0, "1": 1, "0": 0})
    for col, valid in {
        "age": d.age.between(0, 100),
        "delivery_rating": d.delivery_rating.between(1, 5),
        "restaurant_rating": d.restaurant_rating.between(1, 5),
        **{c: d[c].ge(0) for c in ["order_value", "discount", "final_amount",
                                    "distance_km", "delivery_minutes"]},
    }.items():
        audit[f"{col}_invalid_to_null"] = int((d[col].notna() & ~valid).sum())
        d.loc[~valid, col] = np.nan
    cancelled = d.order_status.eq("Cancelled")
    audit["cancelled_delivery_observations_excluded"] = int(
        (cancelled & d.delivery_minutes.notna()).sum())
    d.loc[cancelled, ["delivery_minutes", "delivery_rating", "restaurant_rating"]] = np.nan
    d.loc[~cancelled, "cancellation_reason"] = pd.NA
    fill = (~cancelled & d.final_amount.isna() & d.order_value.notna()
            & d.discount.notna() & d.order_value.ge(d.discount))
    d.loc[fill, "final_amount"] = d.loc[fill, "order_value"] - d.loc[fill, "discount"]
    audit["delivered_amounts_reconstructed"] = int(fill.sum())
    audit["delivered_amounts_missing"] = int((~cancelled & d.final_amount.isna()).sum())
    audit["observed_amount_mismatches"] = int((
        (d.order_value - d.discount - d.final_amount).abs() > 0.01).sum())
    audit["customer_ids_with_conflicting_attributes"] = int(
        d.groupby("customer_id")[["age", "gender"]].nunique().gt(1).any(axis=1).sum())
    audit["restaurant_ids_with_conflicting_attributes"] = int(
        d.groupby("restaurant_id")[["restaurant_name", "cuisine"]].nunique().gt(1).any(axis=1).sum())
    d["customer_profile_id"] = [profile_id((i, None if pd.isna(a) else int(a), g))
        for i, a, g in d[["customer_id", "age", "gender"]].itertuples(index=False, name=None)]
    d["restaurant_profile_id"] = [profile_id((i, n, c))
        for i, n, c in d[["restaurant_id", "restaurant_name", "cuisine"]].itertuples(index=False, name=None)]
    d["day_type"] = pd.to_datetime(d.order_date).dt.day_of_week.map(
        lambda x: None if pd.isna(x) else ("Weekend" if x >= 5 else "Weekday"))
    d["age_group"] = pd.cut(d.age, [0, 17, 24, 34, 44, 54, 100],
        labels=["0–17", "18–24", "25–34", "35–44", "45–54", "55–100"],
        include_lowest=True).astype("string")
    d["delivery_category"] = pd.cut(d.delivery_minutes, [-np.inf, 30, 60, np.inf],
        labels=["Fast", "Moderate", "Slow"], right=False).astype("string")
    d["estimated_profit"] = (d.final_amount * d.margin_ratio).where(~cancelled)
    return d, audit


def tables(d):
    return {
        "customers": d[["customer_id"]].drop_duplicates(),
        "customer_profiles": d[["customer_profile_id", "customer_id", "age", "gender"]]
            .drop_duplicates().rename(columns={"customer_profile_id": "profile_id"}),
        "restaurants": d[["restaurant_id"]].drop_duplicates(),
        "restaurant_profiles": d[["restaurant_profile_id", "restaurant_id", "restaurant_name", "cuisine"]]
            .drop_duplicates().rename(columns={"restaurant_profile_id": "profile_id"}),
        "orders": d[["order_id", "customer_profile_id", "restaurant_profile_id", "city", "area",
                     "order_date", "peak_hour", "payment_mode", "order_status", "cancellation_reason",
                     "order_value", "discount", "final_amount", "margin_ratio"]],
        "deliveries": d[["order_id", "partner_id", "distance_km", "delivery_minutes",
                         "delivery_rating", "restaurant_rating"]],
    }


def write_database(d, output, mysql_url=None):
    frames = tables(d)
    statements = [s.strip() for s in (HERE / "schema.sql").read_text(encoding="utf-8").split(";") if s.strip()]
    if mysql_url:
        from sqlalchemy import create_engine
        engine = create_engine(mysql_url)
        try:
            with engine.begin() as conn:
                # Existing tables are intentionally never replaced.
                for statement in statements:
                    conn.exec_driver_sql(statement)
                for name, frame in frames.items():
                    frame.to_sql(name, conn, if_exists="append", index=False, chunksize=1000)
        finally:
            engine.dispose()
        return
    temp = output.with_suffix(".tmp.sqlite")
    if temp.exists():
        raise FileExistsError(f"Remove incomplete build first: {temp}")
    try:
        with closing(sqlite3.connect(temp)) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            for statement in statements:
                conn.execute(statement)
            for name, frame in frames.items():
                frame.to_sql(name, conn, if_exists="append", index=False, chunksize=1000)
            assert conn.execute("SELECT COUNT(*) FROM order_details").fetchone()[0] == len(d)
            assert not conn.execute("PRAGMA foreign_key_check").fetchall()
        temp.replace(output)
    finally:
        temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--mysql", action="store_true", help="Load into an empty MySQL database using DATABASE_URL")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    d, audit = prepare(args.source)
    if args.mysql:
        import os
        write_database(d, None, os.environ["DATABASE_URL"])
        return
    write_database(d, args.output / "food_delivery.sqlite")
    d.to_csv(args.output / "analytics.csv", index=False)
    (args.output / "quality.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
