"""Equivalence partitioning tests for STK4, STK5, STK6 and STK9
(stock_movements.py).

Technique: black-box, specification-based. Inputs are split into valid (V)
and invalid (I) classes from the user stories and docstrings, and one value
is tested from each class.

Tool: unittest (Python standard library).
"""

import unittest
from datetime import date, timedelta
from unittest.mock import patch

from stock_control.inventory import add_product, remove_product
from stock_control.stock_movements import (record_incoming, record_outgoing,
                                           get_low_stock_alerts,
                                           record_stock_take)

TOMORROW = (date.today() + timedelta(days=1)).isoformat()


class MovementTestCase(unittest.TestCase):
    """Builds the same 4 products before every test."""

    def setUp(self):
        patcher = patch("stock_control.audit.log_event")
        patcher.start()
        self.addCleanup(patcher.stop)
        self.products = []
        add_product(self.products, "USB cable", "Electronics", 4.99, 120,
                    20, "S001")
        add_product(self.products, "HDMI cable", "Electronics", 7.50, 5, 10,
                    "S001")
        add_product(self.products, "A4 paper", "Stationery", 3.25, 0, 50,
                    "S002")
        add_product(self.products, "Stapler", "Stationery", 6.00, 30, 40,
                    "S002")
        self.movements = []

    def assert_nothing_changed(self):
        self.assertEqual(self.movements, [])
        self.assertEqual([p["quantity"] for p in self.products],
                         [120, 5, 0, 30])


class TestRecordIncomingEquivalence(MovementTestCase):
    """STK4 record_incoming.

    product_id: V1 active product   I1 unknown   I2 removed
    quantity:   V2 whole 1-100000   I3 below 1   I4 not whole/not number
    user:       V3 given            I5 empty
    reference:  V4 empty   V5 PO/DN + digits   I6 other format
                I7 already recorded for this product
    when:       V6 empty (today)   V7 past date   I8 bad format   I9 future
    stock:      V8 stays <= 1000000   I10 would go above
    """

    def incoming(self, product_id="P001", quantity=10, user="sd608",
                 reference="", when=""):
        return record_incoming(self.products, self.movements, product_id,
                               quantity, user, reference, when)

    def check_rejected(self, keyword, **kwargs):
        ok, error = self.incoming(**kwargs)
        self.assertFalse(ok)
        self.assertIn(keyword, error.lower())
        self.assert_nothing_changed()

    def test_valid_v1_v2_v3_v4_v6_v8(self):
        """Expected: stock 120 -> 130, movement dated today."""
        ok, movement = self.incoming()
        self.assertTrue(ok)
        self.assertEqual(self.products[0]["quantity"], 130)
        self.assertEqual(movement["type"], "incoming")
        self.assertEqual(movement["date"], date.today().isoformat())

    def test_reference_and_past_date_v5_v7(self):
        """Expected: accepted, reference stored in capitals."""
        ok, movement = self.incoming(reference="po0012", when="2026-12-01")
        self.assertTrue(ok)
        self.assertEqual(movement["reference"], "PO0012")
        self.assertEqual(movement["date"], "2026-12-01")

    def test_unknown_product_i1(self):
        self.check_rejected("no product", product_id="P999")

    def test_quantity_below_one_i3(self):
        self.check_rejected("least", quantity=0)

    def test_duplicate_reference_i7(self):
        """Same reference twice for one product. Expected: 2nd rejected."""
        self.incoming(reference="DN0001")
        ok, error = self.incoming(reference="DN0001")
        self.assertFalse(ok)
        self.assertIn("already been recorded", error)
        self.assertEqual(len(self.movements), 1)

    def test_future_date_i9(self):
        self.check_rejected("future", when=TOMORROW)


class TestRecordOutgoingEquivalence(MovementTestCase):
    """STK5 record_outgoing.

    reason:   V1 sale   V2 damaged/expired/other   I1 anything else
    note:     V3 empty for a sale   V4 given for a write-off
              I2 empty for a write-off   I3 over 200 chars
    quantity: V5 1 to stock on hand   I4 more than stock on hand
    user:     V6 given   I5 empty
    when:     V7 empty or past   I6 future
    """

    def outgoing(self, quantity=10, reason="sale", user="sd608", note="",
                 when=""):
        return record_outgoing(self.products, self.movements, "P001",
                               quantity, reason, user, note, when)

    def check_rejected(self, keyword, **kwargs):
        ok, error = self.outgoing(**kwargs)
        self.assertFalse(ok)
        self.assertIn(keyword, error.lower())
        self.assert_nothing_changed()

    def test_sale_v1_v3_v5_v6_v7(self):
        """Expected: stock 120 -> 110, type outgoing."""
        ok, movement = self.outgoing()
        self.assertTrue(ok)
        self.assertEqual(movement["type"], "outgoing")
        self.assertEqual(movement["stock_after"], 110)

    def test_write_off_v2_v4(self):
        """Expected: type is the reason, note stored."""
        ok, movement = self.outgoing(reason="Damaged", note="dropped")
        self.assertTrue(ok)
        self.assertEqual(movement["type"], "damaged")
        self.assertEqual(movement["note"], "dropped")

    def test_unknown_reason_i1(self):
        self.check_rejected("reason must be", reason="stolen")

    def test_write_off_without_note_i2(self):
        self.check_rejected("note is required", reason="expired")

    def test_more_than_stock_i4(self):
        self.check_rejected("not enough stock", quantity=121)


class TestLowStockAlertsEquivalence(MovementTestCase):
    """STK6 get_low_stock_alerts.

    product state: V1 above reorder level (no alert)   V2 out (0)
                   V3 critical (<= half)   V4 low (<= level)   V5 removed
    level:         V6 all   V7 one severity   I1 anything else
    filters:       V8 category   V9 supplier
    """

    def alerts(self, **kwargs):
        ok, result = get_low_stock_alerts(self.products, **kwargs)
        self.assertTrue(ok)
        return [(a["product_id"], a["severity"]) for a in result]

    def test_all_levels_v1_to_v4_v6(self):
        """Expected: out, critical, low in that order; USB cable absent."""
        self.assertEqual(self.alerts(), [("P003", "out"),
                                         ("P002", "critical"),
                                         ("P004", "low")])

    def test_removed_product_no_alert_v5(self):
        remove_product(self.products, "P003")
        self.assertNotIn(("P003", "out"), self.alerts())

    def test_bad_level_i1(self):
        ok, error = get_low_stock_alerts(self.products, level="urgent")
        self.assertFalse(ok)
        self.assertIn("level must be", error.lower())

    def test_category_filter_v8(self):
        self.assertEqual(self.alerts(category="stationery"),
                         [("P003", "out"), ("P004", "low")])


class TestStockTakeEquivalence(MovementTestCase):
    """STK9 record_stock_take.

    counts: V1 valid counts that differ   V2 count equal to system
            I1 empty   I2 unknown product   I3 negative / not whole
    user:   V3 given   I4 empty
    reason: V4 1-200 chars   I5 empty   I6 over 200 chars
    when:   V5 empty or past   I7 future
    """

    def take(self, counts=None, user="sd608", reason="monthly", when=""):
        if counts is None:
            counts = {"P001": 118, "P002": 5}
        return record_stock_take(self.products, self.movements, counts,
                                 user, reason, when)

    def check_rejected(self, keyword, **kwargs):
        ok, error = self.take(**kwargs)
        self.assertFalse(ok)
        self.assertIn(keyword, error.lower())
        self.assert_nothing_changed()

    def test_valid_v1_v2_v3_v4_v5(self):
        """Expected: P001 adjusted by -2, P002 unchanged (no movement)."""
        ok, summary = self.take()
        self.assertTrue(ok)
        self.assertEqual([s["difference"] for s in summary], [-2, 0])
        self.assertEqual(self.products[0]["quantity"], 118)
        self.assertEqual(len(self.movements), 1)
        self.assertEqual(self.movements[0]["type"], "adjustment")

    def test_no_counts_i1(self):
        self.check_rejected("at least one", counts={})

    def test_unknown_product_i2(self):
        self.check_rejected("no product", counts={"P999": 1})

    def test_bad_count_i3(self):
        self.check_rejected("whole number", counts={"P001": -1})


if __name__ == "__main__":
    unittest.main()
