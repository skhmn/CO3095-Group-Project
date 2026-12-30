"""Boundary value analysis tests for edit_supplier (SUP3)."""

import unittest

from stock_control.suppliers import edit_supplier


class TestEditSupplierBoundary(unittest.TestCase):

    def setUp(self):
        self.suppliers = [
            {"supplier_id": "S001", "name": "Paco", "email": "paco@mail.com",
             "phone": "07872645638", "category": "food",
             "lead_time_days": 10, "active": True}
        ]

    # phone length, just below the boundary: 10 digits is invalid
    def test_phone_10_digits(self):
        ok, result = edit_supplier(self.suppliers, "S001",
                                   {"phone": "1" * 10})
        self.assertFalse(ok)
        self.assertEqual(result, "Phone must have 11 digits")

    # phone length, on the boundary: 11 digits is valid
    def test_phone_11_digits(self):
        ok, result = edit_supplier(self.suppliers, "S001",
                                   {"phone": "1" * 11})
        self.assertTrue(ok)
        self.assertEqual(result["phone"], "1" * 11)

    # phone length, just above the boundary: 12 digits is invalid
    def test_phone_12_digits(self):
        ok, result = edit_supplier(self.suppliers, "S001",
                                   {"phone": "1" * 12})
        self.assertFalse(ok)
        self.assertEqual(result, "Phone must have 11 digits")

    # lead time, just below the lower boundary: 0 is invalid
    def test_lead_time_0(self):
        ok, result = edit_supplier(self.suppliers, "S001",
                                   {"lead_time_days": 0})
        self.assertFalse(ok)
        self.assertEqual(result, "Lead time must be between 1 and 60 days")

    # lead time, lower boundary: 1 is valid
    def test_lead_time_1(self):
        ok, result = edit_supplier(self.suppliers, "S001",
                                   {"lead_time_days": 1})
        self.assertTrue(ok)
        self.assertEqual(result["lead_time_days"], 1)

    # lead time, upper boundary: 60 is valid
    def test_lead_time_60(self):
        ok, result = edit_supplier(self.suppliers, "S001",
                                   {"lead_time_days": 60})
        self.assertTrue(ok)
        self.assertEqual(result["lead_time_days"], 60)

    # lead time, just above the upper boundary: 61 is invalid
    def test_lead_time_61(self):
        ok, result = edit_supplier(self.suppliers, "S001",
                                   {"lead_time_days": 61})
        self.assertFalse(ok)
        self.assertEqual(result, "Lead time must be between 1 and 60 days")


if __name__ == "__main__":
    unittest.main()
