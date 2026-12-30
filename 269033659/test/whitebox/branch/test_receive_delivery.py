"""Branch testing for receive_delivery (SUP7)."""

import unittest

from stock_control.purchase_orders import receive_delivery


class TestReceiveDeliveryBranch(unittest.TestCase):

    def setUp(self):
        self.products = [
            {"product_id": "P001", "quantity": 1},
            {"product_id": "P002", "quantity": 2}
        ]
        self.orders = [
            {"order_id": "PO001", "status": "CANCELLED", "items": []},
            {"order_id": "PO002", "status": "APPROVED", "items": [
                {"product_id": "P001", "quantity": 6},
                {"product_id": "P002", "quantity": 3},
                {"product_id": "P050", "quantity": 1}]},
            {"order_id": "PO003", "status": "APPROVED", "items": [
                {"product_id": "P001", "quantity": 6},
                {"product_id": "P002", "quantity": 3}]}
        ]

    def receive(self, order_id, received_items):
        return receive_delivery(self.orders, self.products, order_id,
                                received_items)

    # all the errors are False, complete stays True
    def test_order_complete(self):
        ok, result = self.receive("PO003", {"P001": 6, "P002": 3})
        self.assertTrue(ok)
        self.assertEqual(result["status"], "RECEIVED")
        self.assertEqual(self.products[0]["quantity"], 7)

    # branch: a line is not complete -> True
    def test_order_not_complete(self):
        ok, result = self.receive("PO003", {"P002": 3})
        self.assertTrue(ok)
        self.assertEqual(result["status"], "PARTIAL")
        self.assertEqual(self.products[1]["quantity"], 5)

    # branch: order is None -> True
    def test_order_not_found(self):
        ok, result = self.receive("PO050", {"P001": 1})
        self.assertFalse(ok)
        self.assertEqual(result, "Order not found")

    # branch: status is not APPROVED or PARTIAL -> True
    def test_wrong_status(self):
        ok, result = self.receive("PO001", {"P001": 1})
        self.assertFalse(ok)
        self.assertEqual(result, "Only approved orders can be received")

    # branch: no products -> True
    def test_nothing_received(self):
        ok, result = self.receive("PO002", {})
        self.assertFalse(ok)
        self.assertEqual(result, "No products received")

    # branch: line is None -> True
    def test_product_not_in_order(self):
        ok, result = self.receive("PO002", {"P070": 1})
        self.assertFalse(ok)
        self.assertEqual(result, "Product not in this order: P070")

    # branch: quantity is 0 or less -> True
    def test_wrong_quantity(self):
        ok, result = self.receive("PO002", {"P001": -2})
        self.assertFalse(ok)
        self.assertEqual(result, "Quantity must be more than 0")

    # branch: quantity is more than the missing units -> True
    def test_too_many_units(self):
        ok, result = self.receive("PO002", {"P001": 20})
        self.assertFalse(ok)
        self.assertEqual(result, "More units than ordered: P001")

    # branch: product is None -> True
    def test_product_not_found(self):
        ok, result = self.receive("PO002", {"P050": 1})
        self.assertFalse(ok)
        self.assertEqual(result, "Product not found: P050")


if __name__ == "__main__":
    unittest.main()
