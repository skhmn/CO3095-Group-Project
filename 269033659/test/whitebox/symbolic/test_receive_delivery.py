"""Symbolic execution tests for receive_delivery (SUP7).

Symbols: ID = order id, IL = id in the list, E = order status,
L = received items, IP = product id, PP = product id in the order,
PL = product id in the products list, C = quantity, F = missing units
The loops run once, with one order, one product and one item.
"""

import unittest

from stock_control.purchase_orders import receive_delivery


class TestReceiveDeliverySymbolic(unittest.TestCase):

    # F is always 10
    def receive(self, order_id, status, stock_id, received_items):
        orders = [{"order_id": "PO001", "status": status, "items": [
            {"product_id": "P001", "quantity": 10}]}]
        products = [{"product_id": stock_id, "quantity": 5}]
        return receive_delivery(orders, products, order_id, received_items)

    # P1: ID != IL
    def test_path_1(self):
        ok, result = self.receive("PO002", "PENDING", "P001", {})
        self.assertFalse(ok)
        self.assertEqual(result, "Order not found")

    # P2: ID == IL and E is not APPROVED or PARTIAL
    def test_path_2(self):
        ok, result = self.receive("PO001", "PENDING", "P001", {})
        self.assertFalse(ok)
        self.assertEqual(result, "Only approved orders can be received")

    # P3: conditions before are False and L is empty
    def test_path_3(self):
        ok, result = self.receive("PO001", "APPROVED", "P001", {})
        self.assertFalse(ok)
        self.assertEqual(result, "No products received")

    # P4: conditions before are False and IP != PP
    def test_path_4(self):
        ok, result = self.receive("PO001", "APPROVED", "P001", {"P002": 4})
        self.assertFalse(ok)
        self.assertEqual(result, "Product not in this order: P002")

    # P5: conditions before are False and C<= 0
    def test_path_5(self):
        ok, result = self.receive("PO001", "APPROVED", "P001", {"P001": -4})
        self.assertFalse(ok)
        self.assertEqual(result, "Quantity must be more than 0")

    # P6: conditions before are False and C > F
    def test_path_6(self):
        ok, result = self.receive("PO001", "APPROVED", "P001", {"P001": 40})
        self.assertFalse(ok)
        self.assertEqual(result, "More units than ordered: P001")

    # P7: conditions before are False and IP != PL
    def test_path_7(self):
        ok, result = self.receive("PO001", "APPROVED", "P003", {"P001": 4})
        self.assertFalse(ok)
        self.assertEqual(result, "Product not found: P001")

    # P8: all the errors are False and C < F
    def test_path_8(self):
        ok, result = self.receive("PO001", "APPROVED", "P001", {"P001": 4})
        self.assertTrue(ok)
        self.assertEqual(result["status"], "PARTIAL")

    # P9: all the errors are False and C == F
    def test_path_9(self):
        ok, result = self.receive("PO001", "APPROVED", "P001", {"P001": 10})
        self.assertTrue(ok)
        self.assertEqual(result["status"], "RECEIVED")


if __name__ == "__main__":
    unittest.main()
