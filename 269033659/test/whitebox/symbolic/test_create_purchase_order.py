"""Symbolic execution tests for create_purchase_order (SUP4).

Symbols: ID = supplier id, IL = id in the list, A = supplier is active,
L = list of items, IP = product id, PL = product id in the products list,
PA = product is active, IU = ids already used, C = quantity
The items loop runs once, only P5 needs two items.
"""

import unittest

from stock_control.purchase_orders import create_purchase_order


class TestCreatePurchaseOrderSymbolic(unittest.TestCase):

    def create(self, supplier_id, active, items):
        suppliers = [{"supplier_id": "S001", "active": active}]
        products = [
            {"product_id": "P001", "unit_price": 5.0, "active": True}
        ]
        return create_purchase_order([], suppliers, products, supplier_id,
                                     items)

    # P1: ID != IL
    def test_path_1(self):
        ok, result = self.create("S002", True, [])
        self.assertFalse(ok)
        self.assertEqual(result, "Supplier not found")

    # P2: ID == IL and A is False
    def test_path_2(self):
        ok, result = self.create("S001", False, [])
        self.assertFalse(ok)
        self.assertEqual(result, "Supplier is not active")

    # P3: conditions before are False and L is empty
    def test_path_3(self):
        ok, result = self.create("S001", True, [])
        self.assertFalse(ok)
        self.assertEqual(result, "The order needs at least one product")

    # P4: conditions before are False and (IP != PL or PA is False)
    def test_path_4(self):
        ok, result = self.create("S001", True, [
            {"product_id": "P002", "quantity": 4}])
        self.assertFalse(ok)
        self.assertEqual(result, "Product not found: P002")

    # P5: conditions before are False and IP in IU (second item)
    def test_path_5(self):
        ok, result = self.create("S001", True, [
            {"product_id": "P001", "quantity": 4},
            {"product_id": "P001", "quantity": 4}])
        self.assertFalse(ok)
        self.assertEqual(result, "Product repeated in the order: P001")

    # P6: conditions before are False and C <= 0
    def test_path_6(self):
        ok, result = self.create("S001", True, [
            {"product_id": "P001", "quantity": -1}])
        self.assertFalse(ok)
        self.assertEqual(result, "Quantity must be more than 0")

    # P7: all the conditions are False, the order is created
    def test_path_7(self):
        ok, result = self.create("S001", True, [
            {"product_id": "P001", "quantity": 4}])
        self.assertTrue(ok)
        self.assertEqual(result["total"], 20.0)
        self.assertEqual(result["status"], "PENDING")


if __name__ == "__main__":
    unittest.main()
