"""Equivalence partitioning tests for add_supplier (SUP1)."""

import unittest

from stock_control.suppliers import add_supplier


class TestAddSupplierEquivalence(unittest.TestCase):

    def setUp(self):
        self.suppliers = []

    # valid class: all fields correct
    def test_valid_supplier(self):
        ok, result = add_supplier(self.suppliers, "Paco", "paco@mail.com",
                                  "07872645638", "food", 10)
        self.assertTrue(ok)
        self.assertEqual(result["supplier_id"], "S001")
        self.assertEqual(len(self.suppliers), 1)

    # invalid class: empty name
    def test_empty_name(self):
        ok, result = add_supplier(self.suppliers, "", "paco@mail.com",
                                  "07872645638", "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Name cannot be empty")

    # invalid class: name already exists
    def test_duplicate_name(self):
        add_supplier(self.suppliers, "Paco", "paco@mail.com",
                     "07872645638", "food", 10)
        ok, result = add_supplier(self.suppliers, "paco", "other@mail.com",
                                  "07872645639", "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "A supplier with this name already exists")

    # invalid class: name over 50 characters
    def test_name_too_long(self):
        ok, result = add_supplier(self.suppliers, "a" * 60, "paco@mail.com",
                                  "07872645638", "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Name is too long (max 50 characters)")

    # invalid class: email without @
    def test_email_without_at(self):
        ok, result = add_supplier(self.suppliers, "Paco", "pacomail.com",
                                  "07872645638", "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Invalid email")

    # invalid class: email without dot
    def test_email_without_dot(self):
        ok, result = add_supplier(self.suppliers, "Paco", "paco@mailcom",
                                  "07872645638", "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Invalid email")

    # invalid class: phone with letters
    def test_phone_with_letters(self):
        ok, result = add_supplier(self.suppliers, "Paco", "paco@mail.com",
                                  "0787264563a", "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Phone must contain only digits")

    # invalid class: phone without 11 digits
    def test_phone_wrong_length(self):
        ok, result = add_supplier(self.suppliers, "Paco", "paco@mail.com",
                                  "0787264563", "food", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Phone must have 11 digits")

    # invalid class: category not in the list
    def test_invalid_category(self):
        ok, result = add_supplier(self.suppliers, "Paco", "paco@mail.com",
                                  "07872645638", "toys", 10)
        self.assertFalse(ok)
        self.assertEqual(result, "Invalid category")

    # invalid class: lead time below the range
    def test_lead_time_too_low(self):
        ok, result = add_supplier(self.suppliers, "Paco", "paco@mail.com",
                                  "07872645638", "food", -5)
        self.assertFalse(ok)
        self.assertEqual(result, "Lead time must be between 1 and 60 days")

    # invalid class: lead time above the range
    def test_lead_time_too_high(self):
        ok, result = add_supplier(self.suppliers, "Paco", "paco@mail.com",
                                  "07872645638", "food", 100)
        self.assertFalse(ok)
        self.assertEqual(result, "Lead time must be between 1 and 60 days")


if __name__ == "__main__":
    unittest.main()
