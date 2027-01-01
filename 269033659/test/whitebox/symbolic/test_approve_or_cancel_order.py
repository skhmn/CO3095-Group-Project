"""Symbolic execution tests for approve_or_cancel_order (SUP6).

Symbols: ID = order id, IL = id in the list, AC = action,
E = order status, R = user role
The loop runs once, with one order in the list.
"""

import unittest

from stock_control.purchase_orders import approve_or_cancel_order


class TestApproveOrCancelSymbolic(unittest.TestCase):

    def run_action(self, order_id, status, action, user_role):
        orders = [{"order_id": "PO001", "status": status}]
        return approve_or_cancel_order(orders, order_id, action, user_role)

    # P1: ID != IL
    def test_path_1(self):
        ok, result = self.run_action("PO002", "PENDING", "approve", "staff")
        self.assertFalse(ok)
        self.assertEqual(result, "Order not found")

    # P2: ID == IL and AC is not approve or cancel
    def test_path_2(self):
        ok, result = self.run_action("PO001", "PENDING", "delete", "staff")
        self.assertFalse(ok)
        self.assertEqual(result, "Action must be approve or cancel")

    # P3: conditions before are False and E == CANCELLED
    def test_path_3(self):
        ok, result = self.run_action("PO001", "CANCELLED", "approve",
                                     "staff")
        self.assertFalse(ok)
        self.assertEqual(result, "Order is already cancelled")

    # P4: conditions before are False and E == RECEIVED
    def test_path_4(self):
        ok, result = self.run_action("PO001", "RECEIVED", "approve", "staff")
        self.assertFalse(ok)
        self.assertEqual(result, "Order has already been received")

    # P5: conditions before are False and AC == approve and R != manager
    def test_path_5(self):
        ok, result = self.run_action("PO001", "PENDING", "approve", "staff")
        self.assertFalse(ok)
        self.assertEqual(result, "Only managers can approve orders")

    # P6: AC == approve and R == manager and E == APPROVED
    def test_path_6(self):
        ok, result = self.run_action("PO001", "APPROVED", "approve",
                                     "manager")
        self.assertFalse(ok)
        self.assertEqual(result, "Order is already approved")

    # P7: AC == approve and R == manager and E != APPROVED
    def test_path_7(self):
        ok, result = self.run_action("PO001", "PENDING", "approve",
                                     "manager")
        self.assertTrue(ok)
        self.assertEqual(result["status"], "APPROVED")

    # P8: AC == cancel and (E == APPROVED and R != manager)
    def test_path_8(self):
        ok, result = self.run_action("PO001", "APPROVED", "cancel", "staff")
        self.assertFalse(ok)
        self.assertEqual(result, "Only managers can cancel approved orders")

    # P9: AC == cancel and not (E == APPROVED and R != manager)
    def test_path_9(self):
        ok, result = self.run_action("PO001", "PENDING", "cancel", "staff")
        self.assertTrue(ok)
        self.assertEqual(result["status"], "CANCELLED")


if __name__ == "__main__":
    unittest.main()
