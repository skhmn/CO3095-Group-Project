"""Boundary value analysis tests for add_supplier (SUP1)."""

import unittest

from stock_control.suppliers import add_supplier


class TestAddSupplierBoundary(unittest.TestCase):

    def add(self, name, phone, lead_time_days):
        return add_supplier([], name, "paco@mail.com", phone, "food",
                            lead_time_days)

    # name length, lower boundary: 1 character is valid
    def test_name_1_character(self):
        ok, result = self.add("a", "07872645638", 10)
        self.assertTrue(ok)

    # name length, upper boundary: 50 characters is valid
    def test_name_50_characters(self):
        ok, result = self.add("a" * 50, "07872645638", 10)
        self.assertTrue(ok)

    # name length, just above the boundary: 51 characters is invalid
    def test_name_51_characters(self):
        ok, result = self.add("a" * 51, "07872645638", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Name is too long (max 50 characters)")

    # phone length, just below the boundary: 10 digits is invalid
    def test_phone_10_digits(self):
        ok, result = self.add("Paco", "1" * 10, 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Phone must have 11 digits")

    # phone length, on the boundary: 11 digits is valid
    def test_phone_11_digits(self):
        ok, result = self.add("Paco", "1" * 11, 10)
        self.assertTrue(ok)

    # phone length, just above the boundary: 12 digits is invalid
    def test_phone_12_digits(self):
        ok, result = self.add("Paco", "1" * 12, 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Phone must have 11 digits")

    # lead time, just below the lower boundary: 0 is invalid
    def test_lead_time_0(self):
        ok, result = self.add("Paco", "07872645638", 0)
        self.assertFalse(ok)
        self.assertEqual(result, "Lead time must be between 1 and 60 days")

    # lead time, lower boundary: 1 is valid
    def test_lead_time_1(self):
        ok, result = self.add("Paco", "07872645638", 1)
        self.assertTrue(ok)

    # lead time, upper boundary: 60 is valid
    def test_lead_time_60(self):
        ok, result = self.add("Paco", "07872645638", 60)
        self.assertTrue(ok)

    # lead time, just above the upper boundary: 61 is invalid
    def test_lead_time_61(self):
        ok, result = self.add("Paco", "07872645638", 61)
        self.assertFalse(ok)
        self.assertEqual(result, "Lead time must be between 1 and 60 days")


if __name__ == "__main__":
    unittest.main()
