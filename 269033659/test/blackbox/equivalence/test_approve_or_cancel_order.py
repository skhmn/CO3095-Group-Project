"""Equivalence partitioning tests for approve_or_cancel_order (SUP6)."""

import unittest

from stock_control.purchase_orders import approve_or_cancel_order


class TestApproveOrCancelEquivalence(unittest.TestCase):

    def setUp(self):
        self.orders = [
            {"order_id": "PO001", "status": "PENDING"},
            {"order_id": "PO002", "status": "APPROVED"},
            {"order_id": "PO003", "status": "CANCELLED"},
            {"order_id": "PO004", "status": "RECEIVED"}
        ]

    # valid class: a manager approves a pending order
    def test_manager_approves(self):
        ok, result = approve_or_cancel_order(self.orders, "PO001",
                                             "approve", "manager")
        self.assertTrue(ok)
        self.assertEqual(result["status"], "APPROVED")

    # valid class: staff cancels a pending order
    def test_staff_cancels_pending(self):
        ok, result = approve_or_cancel_order(self.orders, "PO001",
                                             "cancel", "staff")
        self.assertTrue(ok)
        self.assertEqual(result["status"], "CANCELLED")

    # valid class: a manager cancels an approved order
    def test_manager_cancels_approved(self):
        ok, result = approve_or_cancel_order(self.orders, "PO002",
                                             "cancel", "manager")
        self.assertTrue(ok)
        self.assertEqual(result["status"], "CANCELLED")

    # invalid class: the order does not exist
    def test_order_not_found(self):
        ok, result = approve_or_cancel_order(self.orders, "PO999",
                                             "approve", "manager")
        self.assertFalse(ok)
        self.assertEqual(result, "Order not found")

    # invalid class: unknown action
    def test_wrong_action(self):
        ok, result = approve_or_cancel_order(self.orders, "PO001",
                                             "delete", "manager")
        self.assertFalse(ok)
        self.assertEqual(result, "Action must be approve or cancel")

    # invalid class: the order is already cancelled
    def test_already_cancelled(self):
        ok, result = approve_or_cancel_order(self.orders, "PO003",
                                             "approve", "manager")
        self.assertFalse(ok)
        self.assertEqual(result, "Order is already cancelled")

    # invalid class: the order is already received
    def test_already_received(self):
        ok, result = approve_or_cancel_order(self.orders, "PO004",
                                             "cancel", "manager")
        self.assertFalse(ok)
        self.assertEqual(result, "Order has already been received")

    # invalid class: the order is already approved
    def test_already_approved(self):
        ok, result = approve_or_cancel_order(self.orders, "PO002",
                                             "approve", "manager")
        self.assertFalse(ok)
        self.assertEqual(result, "Order is already approved")

    # invalid class: staff tries to approve
    def test_staff_approves(self):
        ok, result = approve_or_cancel_order(self.orders, "PO001",
                                             "approve", "staff")
        self.assertFalse(ok)
        self.assertEqual(result, "Only managers can approve orders")

    # invalid class: staff tries to cancel an approved order
    def test_staff_cancels_approved(self):
        ok, result = approve_or_cancel_order(self.orders, "PO002",
                                             "cancel", "staff")
        self.assertFalse(ok)
        self.assertEqual(result, "Only managers can cancel approved orders")


if __name__ == "__main__":
    unittest.main()
