"""
test_return_analysis.py
P10 — Automated Validation & Test Suite (TC-01, TC-02, TC-03, SQL Reconciliation, 5-Product Check)
Project: Product Returns and Refund Analysis
"""

from __future__ import annotations

import sqlite3
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
CLEAN_DATA_EXISTS = (CLEAN_DIR / "returns_clean.csv").exists()

sys.path.insert(0, str(PROJECT_ROOT / "python"))

from analysis_and_kpis import compute_all_kpis, load_clean_data
from data_cleaning import build_merged_order_item_returns, detect_orphan_returns


class TestSyntheticReturnRules(unittest.TestCase):
    """Portable unit tests for TC-01, TC-02, TC-03, and SQL grain logic (always run in CI)."""

    @staticmethod
    def _sample_tables():
        customers = pd.DataFrame([{
            "customer_id": "CST-T1", "country": "USA", "region": "North America",
            "acquisition_channel": "Direct", "preferred_device": "Desktop",
        }])
        products = pd.DataFrame([{
            "product_id": "PRD-T1", "product_name": "Test Item", "category": "Apparel",
            "subcategory": "Dresses", "brand": "Test", "list_price_usd": 100.0,
            "weight_kg": 1.0, "is_active": "Yes",
        }])
        orders = pd.DataFrame([{
            "order_id": "ORD-T1", "customer_id": "CST-T1", "order_date": "2026-01-01",
            "order_month": "2026-01", "sales_channel": "Web Store", "device_type": "Desktop",
            "payment_method": "Card", "shipping_country": "USA", "shipping_region": "North America",
            "order_status": "Delivered", "delivery_days": 3, "fx_rate_to_usd": 1.0,
        }])
        order_items = pd.DataFrame([{
            "order_item_id": "ITM-T1", "order_id": "ORD-T1", "product_id": "PRD-T1",
            "quantity": 4, "unit_price_local": 100.0, "line_discount_local": 0.0,
            "line_total_local": 400.0, "line_total_usd": 400.0, "unit_cost_usd": 50.0,
            "line_profit_usd": 200.0, "currency_code": "USD",
        }])
        return customers, products, orders, order_items

    def test_tc01_synthetic_orphan_return_detected_and_excluded(self) -> None:
        """TC-01: Return without a valid parent order/item is flagged and excluded from line joins."""
        customers, products, orders, order_items = self._sample_tables()
        returns = pd.DataFrame([
            {
                "return_id": "RET-VALID", "order_id": "ORD-T1", "order_item_id": "ITM-T1",
                "product_id": "PRD-T1", "customer_id": "CST-T1", "return_date": "2026-01-10",
                "return_month": "2026-01", "days_to_return": 9, "quantity_returned": 1,
                "return_reason": "Wrong size or fit", "item_condition": "Resellable",
                "refund_amount_local": 100.0, "refund_amount_usd": 100.0, "restocked": "Yes",
                "currency_code": "USD",
            },
            {
                "return_id": "RET-999999", "order_id": "ORD-999999", "order_item_id": "ITM-999999",
                "product_id": "PRD-T1", "customer_id": "CST-T1", "return_date": "2026-01-12",
                "return_month": "2026-01", "days_to_return": 11, "quantity_returned": 2,
                "return_reason": "Damaged on arrival", "item_condition": "Damaged",
                "refund_amount_local": 200.0, "refund_amount_usd": 200.0, "restocked": "No",
                "currency_code": "USD",
            },
        ])
        orphans = detect_orphan_returns(returns, orders, order_items, products, customers)
        self.assertEqual(len(orphans), 1)
        self.assertEqual(orphans.iloc[0]["return_id"], "RET-999999")
        self.assertIn("missing_order_id", orphans.iloc[0]["orphan_reason"])
        self.assertIn("missing_order_item_id", orphans.iloc[0]["orphan_reason"])

        merged = build_merged_order_item_returns({
            "customers": customers, "products": products, "orders": orders,
            "order_items": order_items, "returns": returns,
        })
        self.assertEqual(int(merged["quantity_returned"].sum()), 1)

    def test_tc02_synthetic_partial_return(self) -> None:
        """TC-02: Partial return (1 of 4 units) preserves 3 net retained units."""
        customers, products, orders, order_items = self._sample_tables()
        returns = pd.DataFrame([{
            "return_id": "RET-T1", "order_id": "ORD-T1", "order_item_id": "ITM-T1",
            "product_id": "PRD-T1", "customer_id": "CST-T1", "return_date": "2026-01-10",
            "return_month": "2026-01", "days_to_return": 9, "quantity_returned": 1,
            "return_reason": "Wrong size or fit", "item_condition": "Resellable",
            "refund_amount_local": 100.0, "refund_amount_usd": 100.0, "restocked": "Yes",
            "currency_code": "USD",
        }])
        merged = build_merged_order_item_returns({
            "customers": customers, "products": products, "orders": orders,
            "order_items": order_items, "returns": returns,
        })
        self.assertEqual(int(merged.iloc[0]["quantity_returned"]), 1)
        self.assertEqual(int(merged.iloc[0]["net_units_retained"]), 3)
        self.assertEqual(merged.iloc[0]["is_partial_return"], "Yes")

    def test_tc03_synthetic_repeated_returns_without_fanout(self) -> None:
        """TC-03: Multiple return events on one line sum cleanly without duplicating ordered quantity."""
        customers, products, orders, order_items = self._sample_tables()
        returns = pd.DataFrame([
            {
                "return_id": "RET-T2A", "order_id": "ORD-T1", "order_item_id": "ITM-T1",
                "product_id": "PRD-T1", "customer_id": "CST-T1", "return_date": "2026-01-08",
                "return_month": "2026-01", "days_to_return": 7, "quantity_returned": 1,
                "return_reason": "Wrong size or fit", "item_condition": "Resellable",
                "refund_amount_local": 100.0, "refund_amount_usd": 100.0, "restocked": "Yes",
                "currency_code": "USD",
            },
            {
                "return_id": "RET-T2B", "order_id": "ORD-T1", "order_item_id": "ITM-T1",
                "product_id": "PRD-T1", "customer_id": "CST-T1", "return_date": "2026-01-14",
                "return_month": "2026-01", "days_to_return": 13, "quantity_returned": 2,
                "return_reason": "Changed mind", "item_condition": "Opened",
                "refund_amount_local": 200.0, "refund_amount_usd": 200.0, "restocked": "Yes",
                "currency_code": "USD",
            },
        ])
        merged = build_merged_order_item_returns({
            "customers": customers, "products": products, "orders": orders,
            "order_items": order_items, "returns": returns,
        })
        self.assertEqual(len(merged), 1)
        self.assertEqual(int(merged.iloc[0]["quantity"]), 4)
        self.assertEqual(int(merged.iloc[0]["return_event_count"]), 2)
        self.assertEqual(int(merged.iloc[0]["quantity_returned"]), 3)
        self.assertEqual(int(merged.iloc[0]["net_units_retained"]), 1)

        # Also verify the SQL CTE grain aggregation produces exact 75.00% rate
        conn = sqlite3.connect(":memory:")
        try:
            order_items.to_sql("order_items", conn, index=False)
            returns.to_sql("returns", conn, index=False)
            res = pd.read_sql_query("""
                WITH ret_by_item AS (
                    SELECT order_item_id, SUM(quantity_returned) AS qty_returned
                    FROM returns
                    GROUP BY order_item_id
                )
                SELECT
                    SUM(oi.quantity) AS ordered_qty,
                    SUM(COALESCE(r.qty_returned, 0)) AS returned_qty,
                    ROUND(CAST(SUM(COALESCE(r.qty_returned, 0)) AS REAL) / SUM(oi.quantity) * 100, 2) AS rate_pct
                FROM order_items oi
                LEFT JOIN ret_by_item r ON oi.order_item_id = r.order_item_id
            """, conn)
            self.assertEqual(int(res.iloc[0]["ordered_qty"]), 4)
            self.assertEqual(int(res.iloc[0]["returned_qty"]), 3)
            self.assertEqual(float(res.iloc[0]["rate_pct"]), 75.0)
        finally:
            conn.close()


@unittest.skipUnless(CLEAN_DATA_EXISTS, "Local dataset in data/clean/ not present")
class TestRealDatasetIntegration(unittest.TestCase):
    """End-to-end validation against the 49,449-row cleaned dataset."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.data = load_clean_data(CLEAN_DIR)
        cls.kpis = compute_all_kpis(cls.data)
        cls.conn = sqlite3.connect(":memory:")
        for name in ["customers", "products", "orders", "order_items", "returns"]:
            cls.data[name].to_sql(name, cls.conn, index=False, if_exists="replace")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.conn.close()

    def test_row_counts_and_primary_keys(self) -> None:
        expected_counts = {
            "customers": 3000, "products": 345, "orders": 14000,
            "order_items": 29671, "returns": 2433,
        }
        pks = {
            "customers": "customer_id", "products": "product_id", "orders": "order_id",
            "order_items": "order_item_id", "returns": "return_id",
        }
        for table, expected in expected_counts.items():
            df = self.data[table]
            self.assertEqual(len(df), expected)
            self.assertTrue(df[pks[table]].is_unique)

    def test_real_dataset_tc01_tc02_tc03(self) -> None:
        orphans = detect_orphan_returns(
            self.data["returns"], self.data["orders"], self.data["order_items"],
            self.data["products"], self.data["customers"],
        )
        self.assertEqual(len(orphans), 0)

        merged = self.data["merged"]
        partial_lines = merged[(merged["quantity_returned"] > 0) & (merged["quantity_returned"] < merged["quantity"])]
        self.assertEqual(len(partial_lines), 368)
        self.assertTrue((partial_lines["net_units_retained"] > 0).all())

        returns = self.data["returns"]
        self.assertEqual(int((returns.groupby("order_id")["return_id"].count() > 1).sum()), 203)
        self.assertEqual(int((returns.groupby("customer_id")["return_id"].count() > 1).sum()), 583)

    def test_sql_vs_python_reconciliation_and_five_products(self) -> None:
        sql_cat = pd.read_sql_query("""
            WITH ret_by_item AS (
                SELECT order_item_id, SUM(quantity_returned) AS qty_returned
                FROM returns
                GROUP BY order_item_id
            )
            SELECT
                p.category,
                SUM(oi.quantity) AS units_ordered,
                COALESCE(SUM(r.qty_returned), 0) AS units_returned,
                ROUND(CAST(COALESCE(SUM(r.qty_returned), 0) AS REAL) / SUM(oi.quantity) * 100, 2) AS return_rate_pct
            FROM products p
            JOIN order_items oi ON p.product_id = oi.product_id
            LEFT JOIN ret_by_item r ON oi.order_item_id = r.order_item_id
            GROUP BY p.category
            ORDER BY return_rate_pct DESC
        """, self.conn)

        py_cat = self.kpis["category"][["category", "units_ordered", "units_returned", "return_rate_pct"]]
        pd.testing.assert_frame_equal(sql_cat.reset_index(drop=True), py_cat.reset_index(drop=True))

        expected_five = {
            "PRD-0062": (136, 30, 22.06),
            "PRD-0028": (126, 26, 20.63),
            "PRD-0263": (126, 20, 15.87),
            "PRD-0224": (110, 14, 12.73),
            "PRD-0120": (137, 5, 3.65),
        }
        sql_five = pd.read_sql_query("""
            WITH ret_by_item AS (
                SELECT order_item_id, SUM(quantity_returned) AS qty_returned
                FROM returns
                GROUP BY order_item_id
            )
            SELECT
                p.product_id,
                SUM(oi.quantity) AS units_ordered,
                COALESCE(SUM(r.qty_returned), 0) AS units_returned,
                ROUND(CAST(COALESCE(SUM(r.qty_returned), 0) AS REAL) / SUM(oi.quantity) * 100, 2) AS return_rate_pct
            FROM products p
            JOIN order_items oi ON p.product_id = oi.product_id
            LEFT JOIN ret_by_item r ON oi.order_item_id = r.order_item_id
            WHERE p.product_id IN ('PRD-0062', 'PRD-0028', 'PRD-0263', 'PRD-0224', 'PRD-0120')
            GROUP BY p.product_id
        """, self.conn)

        for _, row in sql_five.iterrows():
            pid = row["product_id"]
            exp_ord, exp_ret, exp_rate = expected_five[pid]
            self.assertEqual(int(row["units_ordered"]), exp_ord)
            self.assertEqual(int(row["units_returned"]), exp_ret)
            self.assertEqual(float(row["return_rate_pct"]), exp_rate)


if __name__ == "__main__":
    unittest.main(verbosity=2)
