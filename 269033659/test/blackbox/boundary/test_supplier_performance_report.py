"""Boundary value analysis tests for supplier_performance_report (SUP8)."""

import unittest

from stock_control.supplier_reports import supplier_performance_report


class TestSupplierPerformanceBoundary(unittest.TestCase):

    def report(self, on_time, late):
        suppliers = [{"supplier_id": "S001", "name": "Fresh Foods",
                      "lead_time_days": 7}]
        # the limit is 2026-12-08, so the 9th is one day late
        good = {"supplier_id": "S001", "status": "RECEIVED",
                "created": "2026-12-01", "received_date": "2026-12-08"}
        bad = {"supplier_id": "S001", "status": "RECEIVED",
               "created": "2026-12-01", "received_date": "2026-12-09"}
        orders = [good] * on_time + [bad] * late
        ok, result = supplier_performance_report(suppliers, orders, "S001")
        return result

    # delivery date, on the boundary: the last day is on time
    def test_last_day(self):
        result = self.report(1, 0)
        self.assertEqual(result["on_time"], 1)
        self.assertEqual(result["late"], 0)

    # delivery date, just above the boundary: one day after is late
    def test_one_day_late(self):
        result = self.report(0, 1)
        self.assertEqual(result["on_time"], 0)
        self.assertEqual(result["late"], 1)

    # rate, on the boundary: 80 is GOOD
    def test_rate_80(self):
        result = self.report(4, 1)
        self.assertEqual(result["on_time_rate"], 80)
        self.assertEqual(result["rating"], "GOOD")

    # rate, just below the boundary: 79 is AVERAGE
    def test_rate_79(self):
        result = self.report(79, 21)
        self.assertEqual(result["on_time_rate"], 79)
        self.assertEqual(result["rating"], "AVERAGE")

    # rate, on the boundary: 50 is AVERAGE
    def test_rate_50(self):
        result = self.report(1, 1)
        self.assertEqual(result["on_time_rate"], 50)
        self.assertEqual(result["rating"], "AVERAGE")

    # rate, just below the boundary: 49 is POOR
    def test_rate_49(self):
        result = self.report(49, 51)
        self.assertEqual(result["on_time_rate"], 49)
        self.assertEqual(result["rating"], "POOR")


if __name__ == "__main__":
    unittest.main()
