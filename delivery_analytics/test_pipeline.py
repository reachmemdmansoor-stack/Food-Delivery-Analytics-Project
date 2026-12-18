"""Run with python -m unittest delivery_analytics.test_pipeline."""
import sqlite3
import unittest
from contextlib import closing

import pandas as pd

from .metrics import summarize
from .pipeline import OUTPUT


class MetricsTests(unittest.TestCase):
    def test_kpis_exclude_cancelled_and_unknown_amounts(self):
        data = pd.DataFrame({
            "order_status": ["Delivered", "Delivered", "Cancelled"],
            "final_amount": [100.0, None, 500.0],
            "estimated_profit": [20.0, None, None],
            "delivery_minutes": [30.0, None, None],
            "delivery_rating": [4.0, None, None],
        })
        s = summarize(data)
        self.assertEqual(s["orders"], 3)
        self.assertEqual(s["revenue"], 100)
        self.assertEqual(s["aov"], 100)
        self.assertEqual(s["margin"], .2)
        self.assertEqual(s["amount_coverage"], .5)
        self.assertAlmostEqual(s["cancel_rate"], 1 / 3)

    def test_no_known_amounts(self):
        data = pd.DataFrame({
            "order_status": ["Cancelled"], "final_amount": [None],
            "estimated_profit": [None], "delivery_minutes": [None], "delivery_rating": [None],
        })
        self.assertTrue(pd.isna(summarize(data)["revenue"]))


class DatabaseTests(unittest.TestCase):
    def test_generated_database_reconciles(self):
        with closing(sqlite3.connect(OUTPUT / "food_delivery.sqlite")) as conn:
            self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
            count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
            self.assertEqual(count, conn.execute("SELECT COUNT(*) FROM order_details").fetchone()[0])
            data = pd.read_csv(OUTPUT / "analytics.csv")
            self.assertEqual(count, len(data))
            revenue = conn.execute(
                "SELECT SUM(final_amount) FROM order_details WHERE order_status='Delivered'"
            ).fetchone()[0]
            self.assertAlmostEqual(revenue, summarize(data)["revenue"], places=2)

    def test_sql_queries_execute(self):
        from .pipeline import HERE
        statements = (HERE / "queries.sql").read_text(encoding="utf-8").split(";")
        with closing(sqlite3.connect(OUTPUT / "food_delivery.sqlite")) as conn:
            for statement in statements:
                if any(line.strip() and not line.lstrip().startswith("--")
                       for line in statement.splitlines()):
                    conn.execute(statement).fetchall()


if __name__ == "__main__":
    unittest.main()
