"""Boundary value analysis tests for STK7 and STK8 (stock_reports.py).

Technique: black-box, specification-based. STK7's date range includes
both ends, so movements on, just before and just after each end date are
tested. STK8's include_zero_stock boundary is quantity 0 vs 1.

Tool: unittest (Python standard library).
"""

import unittest

from stock_control.stock_reports import (get_movement_history,
                                         stock_valuation_report)

PRODUCTS = [{"product_id": "P001", "name": "Item", "category": "General",
             "unit_price": 2.0, "quantity": 0, "reorder_level": 1,
             "supplier_id": "", "active": True}]


def movement(number, when):
    return {"movement_id": f"M{number:04d}", "product_id": "P001",
            "type": "incoming", "quantity": 1, "reference": "", "note": "",
            "user": "u", "date": when, "stock_after": 1}


MOVEMENTS = [movement(1, "2026-12-09"), movement(2, "2026-12-10"),
             movement(3, "2026-12-11"), movement(4, "2026-12-19"),
             movement(5, "2026-12-20"), movement(6, "2026-12-21")]


class TestHistoryDateBoundaries(unittest.TestCase):
    """STK7: range 2026-12-10 to 2026-12-20, both included."""

    def ids(self, start, end):
        ok, history = get_movement_history(PRODUCTS, MOVEMENTS,
                                           start_date=start, end_date=end,
                                           newest_first=False)
        self.assertTrue(ok)
        return [m["movement_id"] for m in history]

    def test_range_includes_both_ends(self):
        """Expected: 10th, 11th, 19th, 20th. Not the 9th or 21st."""
        self.assertEqual(self.ids("2026-12-10", "2026-12-20"),
                         ["M0002", "M0003", "M0004", "M0005"])

    def test_start_one_day_after_end(self):
        """Expected: rejected."""
        ok, _ = get_movement_history(PRODUCTS, MOVEMENTS,
                                     start_date="2026-12-21",
                                     end_date="2026-12-20")
        self.assertFalse(ok)


class TestValuationZeroStockBoundary(unittest.TestCase):
    """STK8: quantity 0 is left out when include_zero_stock is False,
    quantity 1 is kept."""

    def test_quantity_0_and_1(self):
        for quantity, rows in ((0, 0), (1, 1)):
            with self.subTest(quantity=quantity):
                products = [dict(PRODUCTS[0], quantity=quantity)]
                ok, report = stock_valuation_report(
                    products, include_zero_stock=False)
                self.assertEqual(len(report["rows"]), rows)


if __name__ == "__main__":
    unittest.main()
