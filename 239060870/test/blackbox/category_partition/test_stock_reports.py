"""Category partition tests for STK7 and STK8 (stock_reports.py).

Technique: black-box, category partition method (Lab 7). The TSL
specifications are tsl/stk7_movement_history and tsl/stk8_valuation_report;
the frames TSLgenerator made from them are in the matching .tsl files.

Tools: TSLgenerator (test frames), unittest (running the tests).
"""

import unittest

from stock_control.stock_reports import (get_movement_history,
                                         stock_valuation_report)


def product(pid, name, category, price, quantity, supplier, active=True):
    return {"product_id": pid, "name": name, "category": category,
            "unit_price": price, "quantity": quantity, "reorder_level": 5,
            "supplier_id": supplier, "active": active}


# USB 12 x 2.50 = 30, HDMI 0 x 10 = 0, A4 18 x 4 = 72
PRODUCTS = [product("P001", "USB cable", "Electronics", 2.50, 12, "S001"),
            product("P002", "HDMI cable", "Electronics", 10.0, 0, "S002"),
            product("P003", "A4 paper", "Stationery", 4.00, 18, ""),
            product("P004", "Old pen", "Stationery", 1.00, 3, "", False)]


def movement(number, pid, kind, when):
    return {"movement_id": f"M{number:04d}", "product_id": pid,
            "type": kind, "quantity": 1, "reference": "", "note": "",
            "user": "u", "date": when, "stock_after": 1}


MOVEMENTS = [movement(1, "P001", "incoming", "2026-12-01"),
             movement(2, "P002", "incoming", "2026-12-03"),
             movement(3, "P001", "outgoing", "2026-12-05"),
             movement(4, "P004", "damaged", "2026-12-06"),
             movement(5, "P001", "incoming", "2026-12-09")]


class TestMovementHistoryFrames(unittest.TestCase):
    """STK7 get_movement_history: 16 frames."""

    def history(self, **kwargs):
        return get_movement_history(PRODUCTS, MOVEMENTS, **kwargs)

    def ids(self, **kwargs):
        ok, history = self.history(**kwargs)
        self.assertTrue(ok)
        return [m["movement_id"] for m in history]

    def test_frames_2_3_6_7_errors(self):
        for frame, kwargs in ((2, {"product_id": "P999"}),
                              (3, {"movement_type": "stolen"}),
                              (6, {"end_date": "9th Dec"}),
                              (7, {"start_date": "2026-12-09",
                                   "end_date": "2026-12-01"})):
            with self.subTest(frame=frame):
                self.assertFalse(self.history(**kwargs)[0])

    def test_frames_9_to_16(self):
        """product x type x date range (2026-12-02 to 2026-12-08)."""
        frames = [
            (9, "", "", False, ["M0005", "M0004", "M0003", "M0002",
                                "M0001"]),
            (10, "", "", True, ["M0004", "M0003", "M0002"]),
            (11, "", "incoming", False, ["M0005", "M0002", "M0001"]),
            (12, "", "incoming", True, ["M0002"]),
            (13, "P001", "", False, ["M0005", "M0003", "M0001"]),
            (14, "P001", "", True, ["M0003"]),
            (15, "P001", "incoming", False, ["M0005", "M0001"]),
            (16, "P001", "incoming", True, []),
        ]
        for frame, pid, kind, ranged, expected in frames:
            with self.subTest(frame=frame):
                dates = ({"start_date": "2026-12-02",
                          "end_date": "2026-12-08"} if ranged else {})
                self.assertEqual(self.ids(product_id=pid,
                                          movement_type=kind, **dates),
                                 expected)


class TestValuationReportFrames(unittest.TestCase):
    """STK8 stock_valuation_report: 16 frames."""

    def report(self, products=PRODUCTS, **kwargs):
        ok, report = stock_valuation_report(products, **kwargs)
        self.assertTrue(ok)
        return report

    def test_frame_1_invalid_group(self):
        self.assertFalse(stock_valuation_report(PRODUCTS,
                                                group_by="size")[0])

    def test_frames_5_to_16(self):
        """group x category filter x zero stock.
        Expected: (row names, total value)."""
        frames = [
            (5, "product", "", True,
             ["P003 A4 paper", "P001 USB cable", "P002 HDMI cable"], 102.0),
            (6, "product", "", False,
             ["P003 A4 paper", "P001 USB cable"], 102.0),
            (7, "product", "Electronics", True,
             ["P001 USB cable", "P002 HDMI cable"], 30.0),
            (8, "product", "Electronics", False, ["P001 USB cable"], 30.0),
            (9, "category", "", True, ["Stationery", "Electronics"], 102.0),
            (10, "category", "", False, ["Stationery", "Electronics"],
             102.0),
            (11, "category", "Electronics", True, ["Electronics"], 30.0),
            (12, "category", "Electronics", False, ["Electronics"], 30.0),
            (13, "supplier", "", True, ["No supplier", "S001", "S002"],
             102.0),
            (14, "supplier", "", False, ["No supplier", "S001"], 102.0),
            (15, "supplier", "Electronics", True, ["S001", "S002"], 30.0),
            (16, "supplier", "Electronics", False, ["S001"], 30.0),
        ]
        for frame, group, category, zero, names, total in frames:
            with self.subTest(frame=frame):
                report = self.report(group_by=group, category=category,
                                     include_zero_stock=zero)
                self.assertEqual([r["name"] for r in report["rows"]], names)
                self.assertEqual(report["total_value"], total)


if __name__ == "__main__":
    unittest.main()
