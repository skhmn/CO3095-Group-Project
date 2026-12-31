"""Branch testing for supplier_performance_report (SUP8)."""

import unittest

from stock_control.supplier_reports import supplier_performance_report


class TestSupplierPerformanceBranch(unittest.TestCase):

    def setUp(self):
        self.suppliers = [
            {"supplier_id": "S001", "name": "Fresh Foods",
             "lead_time_days": 5},
            {"supplier_id": "S002", "name": "Tech World",
             "lead_time_days": 5}
        ]

    def received(self, received_date):
        return {"supplier_id": "S001", "status": "RECEIVED",
                "created": "2026-11-01", "received_date": received_date}

    # branch: supplier is None -> True
    def test_supplier_not_found(self):
        ok, report = supplier_performance_report(self.suppliers, [], "S050")
        self.assertFalse(ok)
        self.assertEqual(report, "Supplier not found")

    # branches: other supplier -> True, every status -> True and False,
    # no received orders -> True
    def test_order_status(self):
        orders = [
            {"supplier_id": "S002", "status": "PENDING"},
            {"supplier_id": "S001", "status": "CANCELLED"},
            {"supplier_id": "S001", "status": "PARTIAL"},
            {"supplier_id": "S001", "status": "APPROVED"}
        ]
        ok, report = supplier_performance_report(self.suppliers, orders,
                                                 "S001")
        self.assertTrue(ok)
        self.assertEqual(report["total_orders"], 3)
        self.assertEqual(report["cancelled"], 1)
        self.assertEqual(report["partial"], 1)
        self.assertEqual(report["rating"], "NO DATA")

    # branches: on time -> True, rate of 80 or more -> True
    def test_good(self):
        orders = [self.received("2026-11-03")]
        ok, report = supplier_performance_report(self.suppliers, orders,
                                                 "S001")
        self.assertEqual(report["on_time"], 1)
        self.assertEqual(report["rating"], "GOOD")

    # branches: on time -> True and False, rate of 50 or more -> True
    def test_average(self):
        orders = [self.received("2026-11-03"), self.received("2026-11-04"),
                  self.received("2026-11-25")]
        ok, report = supplier_performance_report(self.suppliers, orders,
                                                 "S001")
        self.assertEqual(report["late"], 1)
        self.assertEqual(report["rating"], "AVERAGE")

    # branches: on time -> False, rate of 50 or more -> False
    def test_poor(self):
        orders = [self.received("2026-11-25")]
        ok, report = supplier_performance_report(self.suppliers, orders,
                                                 "S001")
        self.assertEqual(report["on_time"], 0)
        self.assertEqual(report["rating"], "POOR")


if __name__ == "__main__":
    unittest.main()
