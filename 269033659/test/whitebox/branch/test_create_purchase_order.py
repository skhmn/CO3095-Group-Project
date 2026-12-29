"""Branch testing for create_purchase_order (SUP4)."""

import unittest

from stock_control.purchase_orders import create_purchase_order


class TestCreatePurchaseOrderBranch(unittest.TestCase):

    def setUp(self):
        self.suppliers = [
            {"supplier_id": "S001", "active": True},
            {"supplier_id": "S002", "active": False}
        ]
        self.products = [
            {"product_id": "P001", "unit_price": 3.0, "active": True},
            {"product_id": "P002", "unit_price": 10.0, "active": True}
        ]

    def create(self, supplier_id, items):
        return create_purchase_order([], self.suppliers, self.products,
                                     supplier_id, items)

    # all the errors are False, the loop runs twice
    def test_all_false(self):
        ok, result = self.create("S001", [
            {"product_id": "P001", "quantity": 2},
            {"product_id": "P002", "quantity": 1}
        ])
        self.assertTrue(ok)
        self.assertEqual(result["total"], 16.0)

    # branch: supplier is None -> True
    def test_supplier_not_found(self):
        ok, result = self.create("S050", [])
        self.assertFalse(ok)
        self.assertEqual(result, "Supplier not found")

    # branch: supplier is not active -> True
    def test_supplier_not_active(self):
        ok, result = self.create("S002", [])
        self.assertFalse(ok)
        self.assertEqual(result, "Supplier is not active")

    # branch: no items -> True
    def test_no_items(self):
        ok, result = self.create("S001", [])
        self.assertFalse(ok)
        self.assertEqual(result, "The order needs at least one product")

    # branch: product is None -> True
    def test_product_not_found(self):
        ok, result = self.create("S001",
                                 [{"product_id": "P050", "quantity": 2}])
        self.assertFalse(ok)
        self.assertEqual(result, "Product not found: P050")

    # branch: product already in the order -> True
    def test_product_repeated(self):
        ok, result = self.create("S001", [
            {"product_id": "P001", "quantity": 2},
            {"product_id": "P001", "quantity": 5}
        ])
        self.assertFalse(ok)
        self.assertEqual(result, "Product repeated in the order: P001")

    # branch: quantity is 0 or less -> True
    def test_wrong_quantity(self):
        ok, result = self.create("S001",
                                 [{"product_id": "P001", "quantity": -3}])
        self.assertFalse(ok)
        self.assertEqual(result, "Quantity must be more than 0")


if __name__ == "__main__":
    unittest.main()
