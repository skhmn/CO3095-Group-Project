"""Equivalence partitioning tests for supplier_performance_report (SUP8)."""

import unittest

from stock_control.supplier_reports import supplier_performance_report


class TestSupplierPerformanceEquivalence(unittest.TestCase):

    def setUp(self):
        self.suppliers = [
            {"supplier_id": "S001", "name": "Fresh Foods",
             "lead_time_days": 7}
        ]
        self.on_time = {"supplier_id": "S001", "status": "RECEIVED",
                        "created": "2026-12-01",
                        "received_date": "2026-12-04"}
        self.late = {"supplier_id": "S001", "status": "RECEIVED",
                     "created": "2026-12-01",
                     "received_date": "2026-12-18"}

    # valid class: rate of 80 or more, GOOD
    def test_rating_good(self):
        orders = [self.on_time, self.on_time]
        ok, report = supplier_performance_report(self.suppliers, orders,
                                                 "S001")
        self.assertTrue(ok)
        self.assertEqual(report["name"], "Fresh Foods")
        self.assertEqual(report["on_time"], 2)
        self.assertEqual(report["on_time_rate"], 100)
        self.assertEqual(report["rating"], "GOOD")

    # valid class: rate between 50 and 80, AVERAGE
    def test_rating_average(self):
        orders = [self.on_time, self.on_time, self.late]
        ok, report = supplier_performance_report(self.suppliers, orders,
                                                 "S001")
        self.assertTrue(ok)
        self.assertEqual(report["on_time_rate"], 66.7)
        self.assertEqual(report["rating"], "AVERAGE")

    # valid class: rate under 50, POOR
    def test_rating_poor(self):
        orders = [self.on_time, self.late, self.late, self.late]
        ok, report = supplier_performance_report(self.suppliers, orders,
                                                 "S001")
        self.assertTrue(ok)
        self.assertEqual(report["late"], 3)
        self.assertEqual(report["on_time_rate"], 25)
        self.assertEqual(report["rating"], "POOR")

    # valid class: nothing received yet, NO DATA
    def test_no_received_orders(self):
        orders = [
            {"supplier_id": "S001", "status": "PENDING"},
            {"supplier_id": "S001", "status": "PARTIAL"},
            {"supplier_id": "S001", "status": "CANCELLED"}
        ]
        ok, report = supplier_performance_report(self.suppliers, orders,
                                                 "S001")
        self.assertTrue(ok)
        self.assertEqual(report["total_orders"], 3)
        self.assertEqual(report["partial"], 1)
        self.assertEqual(report["cancelled"], 1)
        self.assertEqual(report["rating"], "NO DATA")

    # valid class: orders from other suppliers are not counted
    def test_other_supplier_orders(self):
        orders = [self.on_time,
                  {"supplier_id": "S002", "status": "CANCELLED"}]
        ok, report = supplier_performance_report(self.suppliers, orders,
                                                 "S001")
        self.assertTrue(ok)
        self.assertEqual(report["total_orders"], 1)
        self.assertEqual(report["cancelled"], 0)

    # invalid class: the supplier does not exist
    def test_supplier_not_found(self):
        ok, report = supplier_performance_report(self.suppliers, [], "S999")
        self.assertFalse(ok)
        self.assertEqual(report, "Supplier not found")


if __name__ == "__main__":
    unittest.main()
