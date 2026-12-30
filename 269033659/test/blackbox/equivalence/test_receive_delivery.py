"""Equivalence partitioning tests for receive_delivery (SUP7)."""

import unittest

from stock_control.purchase_orders import receive_delivery


class TestReceiveDeliveryEquivalence(unittest.TestCase):

    def setUp(self):
        self.products = [
            {"product_id": "P001", "quantity": 5},
            {"product_id": "P002", "quantity": 0}
        ]
        self.orders = [
            {"order_id": "PO001", "status": "APPROVED", "items": [
                {"product_id": "P001", "quantity": 10},
                {"product_id": "P002", "quantity": 4}]},
            {"order_id": "PO002", "status": "PENDING", "items": [
                {"product_id": "P001", "quantity": 10}]},
            {"order_id": "PO003", "status": "PARTIAL", "items": [
                {"product_id": "P001", "quantity": 10, "received": 6}]},
            {"order_id": "PO004", "status": "APPROVED", "items": [
                {"product_id": "P999", "quantity": 3}]}
        ]

    # valid class: everything arrives, the order is complete
    def test_full_delivery(self):
        ok, result = receive_delivery(self.orders, self.products, "PO001",
                                      {"P001": 10, "P002": 4})
        self.assertTrue(ok)
        self.assertEqual(result["status"], "RECEIVED")
        self.assertIn("received_date", result)
        self.assertEqual(self.products[0]["quantity"], 15)
        self.assertEqual(self.products[1]["quantity"], 4)

    # valid class: only some units arrive
    def test_partial_delivery(self):
        ok, result = receive_delivery(self.orders, self.products, "PO001",
                                      {"P001": 3})
        self.assertTrue(ok)
        self.assertEqual(result["status"], "PARTIAL")
        self.assertEqual(self.products[0]["quantity"], 8)

    # valid class: the rest of a partial order arrives
    def test_complete_partial_order(self):
        ok, result = receive_delivery(self.orders, self.products, "PO003",
                                      {"P001": 4})
        self.assertTrue(ok)
        self.assertEqual(result["status"], "RECEIVED")
        self.assertEqual(self.products[0]["quantity"], 9)

    # invalid class: the order does not exist
    def test_order_not_found(self):
        ok, result = receive_delivery(self.orders, self.products, "PO999",
                                      {"P001": 1})
        self.assertFalse(ok)
        self.assertEqual(result, "Order not found")

    # invalid class: the order is not approved yet
    def test_order_not_approved(self):
        ok, result = receive_delivery(self.orders, self.products, "PO002",
                                      {"P001": 1})
        self.assertFalse(ok)
        self.assertEqual(result, "Only approved orders can be received")

    # invalid class: nothing received
    def test_no_products(self):
        ok, result = receive_delivery(self.orders, self.products, "PO001", {})
        self.assertFalse(ok)
        self.assertEqual(result, "No products received")

    # invalid class: the product is not in the order
    def test_product_not_in_order(self):
        ok, result = receive_delivery(self.orders, self.products, "PO003",
                                      {"P002": 1})
        self.assertFalse(ok)
        self.assertEqual(result, "Product not in this order: P002")

    # invalid class: negative quantity
    def test_negative_quantity(self):
        ok, result = receive_delivery(self.orders, self.products, "PO001",
                                      {"P001": -5})
        self.assertFalse(ok)
        self.assertEqual(result, "Quantity must be more than 0")

    # invalid class: more units than ordered
    def test_too_many_units(self):
        ok, result = receive_delivery(self.orders, self.products, "PO001",
                                      {"P001": 50})
        self.assertFalse(ok)
        self.assertEqual(result, "More units than ordered: P001")
        self.assertEqual(self.products[0]["quantity"], 5)

    # invalid class: the product is not in the products list
    def test_product_not_found(self):
        ok, result = receive_delivery(self.orders, self.products, "PO004",
                                      {"P999": 1})
        self.assertFalse(ok)
        self.assertEqual(result, "Product not found: P999")


if __name__ == "__main__":
    unittest.main()
