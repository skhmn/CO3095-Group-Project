"""Equivalence partitioning tests for STK7 and STK8 (stock_reports.py).

Technique: black-box, specification-based. Inputs are split into valid (V)
and invalid (I) classes from the user stories and docstrings, and one value
is tested from each class.

Tool: unittest (Python standard library).
"""

import unittest
from unittest.mock import patch

from stock_control.inventory import add_product
from stock_control.stock_movements import record_incoming, record_outgoing
from stock_control.stock_reports import (get_movement_history,
                                         stock_valuation_report)


class ReportTestCase(unittest.TestCase):
    """3 products and 3 movements on different dates."""

    def setUp(self):
        patcher = patch("stock_control.audit.log_event")
        patcher.start()
        self.addCleanup(patcher.stop)
        self.products, self.movements = [], []
        add_product(self.products, "USB cable", "Electronics", 2.50, 10, 5,
                    "S001")
        add_product(self.products, "HDMI cable", "Electronics", 10.00, 0, 5,
                    "S002")
        add_product(self.products, "A4 paper", "Stationery", 4.00, 20, 5)
        record_incoming(self.products, self.movements, "P001", 5, "u",
                        "PO0001", "2026-12-01")
        record_outgoing(self.products, self.movements, "P003", 2, "damaged",
                        "u", "wet", "2026-12-03")
        record_outgoing(self.products, self.movements, "P001", 3, "sale",
                        "u", "", "2026-12-05")


class TestMovementHistoryEquivalence(ReportTestCase):
    """STK7 get_movement_history.

    product_id:    V1 empty (all)   V2 existing   V3 removed product
                   I1 unknown
    movement_type: V4 empty   V5 valid type (any case)   I2 other
    dates:         V6 none   V7 valid range   I3 bad format
                   I4 start after end
    newest_first:  V8 True   V9 False
    """

    def ids(self, **kwargs):
        ok, history = get_movement_history(self.products, self.movements,
                                           **kwargs)
        self.assertTrue(ok)
        return [m["movement_id"] for m in history]

    def check_rejected(self, keyword, **kwargs):
        ok, error = get_movement_history(self.products, self.movements,
                                         **kwargs)
        self.assertFalse(ok)
        self.assertIn(keyword, error.lower())

    def test_all_newest_first_v1_v4_v6_v8(self):
        self.assertEqual(self.ids(), ["M0003", "M0002", "M0001"])

    def test_one_product_v2(self):
        self.assertEqual(self.ids(product_id="P001"), ["M0003", "M0001"])

    def test_unknown_product_i1(self):
        self.check_rejected("no product", product_id="P999")

    def test_type_other_v5(self):
        """A write-off with reason "other" is saved with type "other", so
        it must be possible to filter by it. (Found by random testing.)"""
        record_outgoing(self.products, self.movements, "P001", 1, "other",
                        "u", "lost in post", "2026-12-06")
        self.assertEqual(self.ids(movement_type="other"), ["M0004"])

    def test_unknown_type_i2(self):
        self.check_rejected("movement type", movement_type="stolen")

    def test_date_range_v7(self):
        self.assertEqual(self.ids(start_date="2026-12-02",
                                  end_date="2026-12-05"),
                         ["M0003", "M0002"])

    def test_start_after_end_i4(self):
        self.check_rejected("after end date", start_date="2026-12-05",
                            end_date="2026-12-01")


class TestValuationReportEquivalence(ReportTestCase):
    """STK8 stock_valuation_report.

    group_by:           V1 product   V2 category   V3 supplier   I1 other
    category:           V4 empty   V5 existing
    include_zero_stock: V6 True   V7 False
    product state:      V8 active   V9 removed (never included)
    """

    def report(self, **kwargs):
        ok, report = stock_valuation_report(self.products, **kwargs)
        self.assertTrue(ok)
        return report

    def test_by_product_v1_v4_v6_v8(self):
        """USB 12 x 2.50 = 30, A4 18 x 4 = 72, HDMI 0 x 10 = 0."""
        report = self.report()
        self.assertEqual([r["value"] for r in report["rows"]],
                         [72.0, 30.0, 0.0])
        self.assertEqual(report["total_value"], 102.0)
        self.assertEqual(report["total_units"], 30)

    def test_by_category_v2(self):
        rows = self.report(group_by="category")["rows"]
        self.assertEqual([(r["name"], r["products"]) for r in rows],
                         [("Stationery", 1), ("Electronics", 2)])

    def test_bad_group_i1(self):
        ok, error = stock_valuation_report(self.products, group_by="colour")
        self.assertFalse(ok)
        self.assertIn("group_by", error)

    def test_leave_out_zero_stock_v7(self):
        self.assertEqual(len(self.report(include_zero_stock=False)["rows"]),
                         2)


if __name__ == "__main__":
    unittest.main()
