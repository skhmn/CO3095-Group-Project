"""Equivalence partitioning tests for edit_supplier (SUP3)."""

import unittest

from stock_control.suppliers import add_supplier, edit_supplier


class TestEditSupplierEquivalence(unittest.TestCase):

    def setUp(self):
        self.suppliers = []
        add_supplier(self.suppliers, "Paco", "paco@mail.com",
                     "07872645638", "food", 10)

    # valid class: correct changes
    def test_valid_change(self):
        ok, result = edit_supplier(self.suppliers, "S001",
                                   {"phone": "07999999999"})
        self.assertTrue(ok)
        self.assertEqual(result["phone"], "07999999999")
        self.assertEqual(result["name"], "Paco")

    # valid class: deactivate the supplier
    def test_deactivate(self):
        ok, result = edit_supplier(self.suppliers, "S001", {"active": False})
        self.assertTrue(ok)
        self.assertFalse(result["active"])

    # invalid class: the id does not exist
    def test_supplier_not_found(self):
        ok, result = edit_supplier(self.suppliers, "S999", {"name": "Ana"})
        self.assertFalse(ok)
        self.assertEqual(result, "Supplier not found")

    # invalid class: no changes
    def test_no_changes(self):
        ok, result = edit_supplier(self.suppliers, "S001", {})
        self.assertFalse(ok)
        self.assertEqual(result, "No changes to save")

    # invalid class: empty name
    def test_empty_name(self):
        ok, result = edit_supplier(self.suppliers, "S001", {"name": ""})
        self.assertFalse(ok)
        self.assertEqual(result, "Name cannot be empty")

    # invalid class: email without @
    def test_email_without_at(self):
        ok, result = edit_supplier(self.suppliers, "S001",
                                   {"email": "pacomail.com"})
        self.assertFalse(ok)
        self.assertEqual(result, "Invalid email")

    # invalid class: email without dot
    def test_email_without_dot(self):
        ok, result = edit_supplier(self.suppliers, "S001",
                                   {"email": "paco@mailcom"})
        self.assertFalse(ok)
        self.assertEqual(result, "Invalid email")

    # invalid class: phone with letters
    def test_phone_with_letters(self):
        ok, result = edit_supplier(self.suppliers, "S001",
                                   {"phone": "0787264563a"})
        self.assertFalse(ok)
        self.assertEqual(result, "Phone must have 11 digits")

    # invalid class: phone without 11 digits
    def test_phone_wrong_length(self):
        ok, result = edit_supplier(self.suppliers, "S001",
                                   {"phone": "0787264563"})
        self.assertFalse(ok)
        self.assertEqual(result, "Phone must have 11 digits")

    # invalid class: lead time below the range
    def test_lead_time_too_low(self):
        ok, result = edit_supplier(self.suppliers, "S001",
                                   {"lead_time_days": -5})
        self.assertFalse(ok)
        self.assertEqual(result, "Lead time must be between 1 and 60 days")

    # invalid class: lead time above the range
    def test_lead_time_too_high(self):
        ok, result = edit_supplier(self.suppliers, "S001",
                                   {"lead_time_days": 100})
        self.assertFalse(ok)
        self.assertEqual(result, "Lead time must be between 1 and 60 days")


if __name__ == "__main__":
    unittest.main()
