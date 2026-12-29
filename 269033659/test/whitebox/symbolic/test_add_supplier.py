"""Symbolic execution tests for add_supplier (SUP1).

Symbols: N = name, NL = name already in the list, E = email,
T = phone, C = category, D = lead time days
"""

import unittest

from stock_control.suppliers import add_supplier


class TestAddSupplierSymbolic(unittest.TestCase):

    def add(self, name, email, phone, category, days):
        suppliers = [{"supplier_id": "S001", "name": "Fresh Foods"}]
        return add_supplier(suppliers, name, email, phone, category, days)

    # P1: N is empty
    def test_path_1(self):
        ok, result = self.add("", "paco@mail.com", "07872645638", "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Name cannot be empty")

    # P2: N is not empty and len(N) > 50
    def test_path_2(self):
        ok, result = self.add("a" * 55, "paco@mail.com", "07872645638",
                              "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Name is too long (max 50 characters)")

    # P3: N is not empty and len(N) <= 50 and N == NL
    def test_path_3(self):
        ok, result = self.add("Fresh Foods", "paco@mail.com", "07872645638",
                              "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "A supplier with this name already exists")

    # P4: conditions before are False and E has no "@" "."
    def test_path_4(self):
        ok, result = self.add("Paco", "paco", "07872645638", "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Invalid email")

    # P5: conditions before are False and T is not only digits
    def test_path_5(self):
        ok, result = self.add("Paco", "paco@mail.com", "phone", "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Phone must contain only digits")

    # P6: conditions before are False and len(T) not 11
    def test_path_6(self):
        ok, result = self.add("Paco", "paco@mail.com", "123", "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Phone must have 11 digits")

    # P7: conditions before are False and C is not in the list
    def test_path_7(self):
        ok, result = self.add("Paco", "paco@mail.com", "07872645638",
                              "cars", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Invalid category")

    # P8: conditions before are False and (D < 1 or D > 60)
    def test_path_8(self):
        ok, result = self.add("Paco", "paco@mail.com", "07872645638",
                              "food", 90)
        self.assertFalse(ok)
        self.assertEqual(result, "Lead time must be between 1 and 60 days")

    # P9: all the conditions are False
    def test_path_9(self):
        ok, result = self.add("Paco", "paco@mail.com", "07872645638",
                              "food", 10)
        self.assertTrue(ok)
        self.assertEqual(result["name"], "Paco")

if __name__ == "__main__":
    unittest.main()
