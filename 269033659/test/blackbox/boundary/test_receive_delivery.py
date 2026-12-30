"""Boundary value analysis tests for receive_delivery (SUP7)."""

import unittest

from stock_control.purchase_orders import receive_delivery


class TestReceiveDeliveryBoundary(unittest.TestCase):

    def setUp(self):
        self.products = [{"product_id": "P001", "quantity": 5}]
        self.orders = [
            {"order_id": "PO001", "status": "APPROVED", "items": [
                {"product_id": "P001", "quantity": 10}]}
        ]

    # quantity, just below the lower boundary: 0 is invalid
    def test_quantity_0(self):
        ok, result = receive_delivery(self.orders, self.products, "PO001",
                                      {"P001": 0})
        self.assertFalse(ok)
        self.assertEqual(result, "Quantity must be more than 0")

    # quantity, lower boundary: 1 is valid
    def test_quantity_1(self):
        ok, result = receive_delivery(self.orders, self.products, "PO001",
                                      {"P001": 1})
        self.assertTrue(ok)
        self.assertEqual(result["status"], "PARTIAL")

    # quantity, just below the upper boundary: 9 of 10 is still partial
    def test_quantity_9(self):
        ok, result = receive_delivery(self.orders, self.products, "PO001",
                                      {"P001": 9})
        self.assertTrue(ok)
        self.assertEqual(result["status"], "PARTIAL")

    # quantity, upper boundary: 10 of 10 completes the order
    def test_quantity_10(self):
        ok, result = receive_delivery(self.orders, self.products, "PO001",
                                      {"P001": 10})
        self.assertTrue(ok)
        self.assertEqual(result["status"], "RECEIVED")

    # quantity, just above the upper boundary: 11 of 10 is invalid
    def test_quantity_11(self):
        ok, result = receive_delivery(self.orders, self.products, "PO001",
                                      {"P001": 11})
        self.assertFalse(ok)
        self.assertEqual(result, "More units than ordered: P001")


if __name__ == "__main__":
    unittest.main()
