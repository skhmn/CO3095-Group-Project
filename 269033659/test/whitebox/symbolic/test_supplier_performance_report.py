"""Symbolic execution tests for supplier_performance_report (SUP8).

Symbols: ID = supplier id, IL = id in the list, IP = supplier id in the
order, E = order status, FR = received date, FL = limit date
The orders loop runs once, with one order in the list.
"""

import unittest

from stock_control.supplier_reports import supplier_performance_report


class TestSupplierPerformanceSymbolic(unittest.TestCase):

    # FL is always 2026-12-06 (created on the 1st + 5 days)
    def order(self, supplier_id, status, received_date):
        return {"supplier_id": supplier_id, "status": status,
                "created": "2026-12-01", "received_date": received_date}

    def report(self, supplier_id, orders):
        suppliers = [{"supplier_id": "S001", "name": "Fresh Foods",
                      "lead_time_days": 5}]
        return supplier_performance_report(suppliers, orders, supplier_id)

    # P1: ID != IL
    def test_path_1(self):
        ok, result = self.report("S002", [])
        self.assertFalse(ok)
        self.assertEqual(result, "Supplier not found")

    # P2: ID == IL and IP != ID, the order is not counted
    def test_path_2(self):
        orders = [self.order("S002", "CANCELLED", "")]
        ok, result = self.report("S001", orders)
        self.assertTrue(ok)
        self.assertEqual(result["total_orders"], 0)
        self.assertEqual(result["rating"], "NO DATA")

    # P3: IP == ID and E == CANCELLED
    def test_path_3(self):
        orders = [self.order("S001", "CANCELLED", "")]
        ok, result = self.report("S001", orders)
        self.assertEqual(result["cancelled"], 1)
        self.assertEqual(result["rating"], "NO DATA")

    # P4: IP == ID and E == PARTIAL
    def test_path_4(self):
        orders = [self.order("S001", "PARTIAL", "")]
        ok, result = self.report("S001", orders)
        self.assertEqual(result["partial"], 1)
        self.assertEqual(result["rating"], "NO DATA")

    # P5: IP == ID and E is not CANCELLED, PARTIAL or RECEIVED
    def test_path_5(self):
        orders = [self.order("S001", "PENDING", "")]
        ok, result = self.report("S001", orders)
        self.assertEqual(result["total_orders"], 1)
        self.assertEqual(result["rating"], "NO DATA")

    # P6: IP == ID and E == RECEIVED and FR <= FL, the rate is 100
    def test_path_6(self):
        orders = [self.order("S001", "RECEIVED", "2026-12-03")]
        ok, result = self.report("S001", orders)
        self.assertEqual(result["on_time"], 1)
        self.assertEqual(result["rating"], "GOOD")

    # P7: IP == ID and E == RECEIVED and FR > FL, the rate is 0
    def test_path_7(self):
        orders = [self.order("S001", "RECEIVED", "2026-12-15")]
        ok, result = self.report("S001", orders)
        self.assertEqual(result["late"], 1)
        self.assertEqual(result["rating"], "POOR")


if __name__ == "__main__":
    unittest.main()
