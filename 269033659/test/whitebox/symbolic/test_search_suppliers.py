"""Symbolic execution tests for search_suppliers (SUP2).

Symbols: PC = keyword, FC = category filter, II = include inactive,
A = supplier is active, CP = supplier category
The loop runs once, with one supplier in the list.
"""

import unittest

from stock_control.suppliers import search_suppliers


class TestSearchSuppliersSymbolic(unittest.TestCase):

    def search(self, keyword, category, include_inactive, active):
        suppliers = [
            {"supplier_id": "S001", "name": "Fresh Foods",
             "email": "info@mail.com", "phone": "07872645638",
             "category": "food", "active": active}
        ]
        result = search_suppliers(suppliers, keyword, category,
                                  include_inactive)
        return len(result)

    # P1: A is False and II is False, not added
    def test_path_1(self):
        self.assertEqual(self.search("", "", False, False), 0)

    # P2: conditions before are False and FC is not empty and CP != FC
    def test_path_2(self):
        self.assertEqual(self.search("", "clothing", False, True), 0)

    # P3: conditions before are False and PC is empty, added
    def test_path_3(self):
        self.assertEqual(self.search("", "food", False, True), 1)

    # P4: conditions before are False and PC in name, added
    def test_path_4(self):
        self.assertEqual(self.search("fresh", "food", False, True), 1)

    # P5: conditions before are False and PC in email, added
    def test_path_5(self):
        self.assertEqual(self.search("info", "food", False, True), 1)

    # P6: conditions before are False and PC in phone, added
    def test_path_6(self):
        self.assertEqual(self.search("0787", "food", False, True), 1)

    # P7: conditions before are False and PC == supplier id, added
    def test_path_7(self):
        self.assertEqual(self.search("s001", "food", False, True), 1)

    # P8: all the conditions are False, not added
    def test_path_8(self):
        self.assertEqual(self.search("tech", "food", False, True), 0)


if __name__ == "__main__":
    unittest.main()
