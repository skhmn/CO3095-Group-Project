"""Branch testing for search_suppliers (SUP2)."""

import unittest

from stock_control.suppliers import search_suppliers


class TestSearchSuppliersBranch(unittest.TestCase):

    def setUp(self):
        self.suppliers = [
            {"supplier_id": "S001", "name": "Fresh Foods",
             "email": "info@fresh.com", "phone": "07111111111",
             "category": "food", "active": True},
            {"supplier_id": "S002", "name": "Tech World",
             "email": "sales@tech.com", "phone": "07222222222",
             "category": "electronics", "active": False}
        ]

    # branches: inactive supplier -> True (skipped), empty keyword -> True
    def test_skip_inactive(self):
        result = search_suppliers(self.suppliers, "", "", False)
        self.assertEqual(result, [self.suppliers[0]])

    # branches: with category -> True, different category -> True and False
    def test_category(self):
        result = search_suppliers(self.suppliers, "", "electronics", True)
        self.assertEqual(result, [self.suppliers[1]])

    # branch: keyword in the name -> True
    def test_keyword_in_name(self):
        result = search_suppliers(self.suppliers, "world", "", True)
        self.assertEqual(result, [self.suppliers[1]])

    # branch: keyword in the email -> True
    def test_keyword_in_email(self):
        result = search_suppliers(self.suppliers, "sales", "", True)
        self.assertEqual(result, [self.suppliers[1]])

    # branch: keyword in the phone -> True
    def test_keyword_in_phone(self):
        result = search_suppliers(self.suppliers, "0711", "", True)
        self.assertEqual(result, [self.suppliers[0]])

    # branches: keyword is the id -> True for S001 and False for S002
    def test_keyword_is_id(self):
        result = search_suppliers(self.suppliers, "s001", "", True)
        self.assertEqual(result, [self.suppliers[0]])


if __name__ == "__main__":
    unittest.main()
