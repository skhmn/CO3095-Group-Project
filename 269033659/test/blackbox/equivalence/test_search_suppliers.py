"""Equivalence partitioning tests for search_suppliers (SUP2)."""

import unittest

from stock_control.suppliers import add_supplier, search_suppliers


class TestSearchSuppliersEquivalence(unittest.TestCase):

    def setUp(self):
        self.suppliers = []
        add_supplier(self.suppliers, "Paco Foods", "paco@mail.com",
                     "07872645638", "food", 10)
        add_supplier(self.suppliers, "Tech World", "sales@mail.com",
                     "07999999999", "electronics", 5)
        add_supplier(self.suppliers, "Old Shop", "old@mail.com",
                     "07111111111", "food", 7)
        self.suppliers[2]["active"] = False

    def get_ids(self, results):
        ids = []
        for supplier in results:
            ids.append(supplier["supplier_id"])
        return ids

    def test_empty_keyword(self):
        results = search_suppliers(self.suppliers, "", "", False)
        self.assertEqual(self.get_ids(results), ["S001", "S002"])

    def test_keyword_in_name(self):
        results = search_suppliers(self.suppliers, "world", "", False)
        self.assertEqual(self.get_ids(results), ["S002"])

    def test_keyword_in_email(self):
        results = search_suppliers(self.suppliers, "sales", "", False)
        self.assertEqual(self.get_ids(results), ["S002"])

    def test_keyword_in_phone(self):
        results = search_suppliers(self.suppliers, "0787", "", False)
        self.assertEqual(self.get_ids(results), ["S001"])

    def test_keyword_is_id(self):
        results = search_suppliers(self.suppliers, "s002", "", False)
        self.assertEqual(self.get_ids(results), ["S002"])

    def test_keyword_not_found(self):
        results = search_suppliers(self.suppliers, "zzz", "", False)
        self.assertEqual(self.get_ids(results), [])

    def test_category_found(self):
        results = search_suppliers(self.suppliers, "", "food", False)
        self.assertEqual(self.get_ids(results), ["S001"])

    def test_category_not_found(self):
        results = search_suppliers(self.suppliers, "", "toys", False)
        self.assertEqual(self.get_ids(results), [])

    def test_include_inactive(self):
        results = search_suppliers(self.suppliers, "", "", True)
        self.assertEqual(self.get_ids(results), ["S001", "S002", "S003"])

if __name__ == "__main__":
    unittest.main()
