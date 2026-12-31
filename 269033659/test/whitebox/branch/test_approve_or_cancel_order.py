"""Branch testing for approve_or_cancel_order (SUP6)."""

import unittest

from stock_control.purchase_orders import approve_or_cancel_order


class TestApproveOrCancelBranch(unittest.TestCase):

    def run_action(self, status, action, user_role):
        orders = [{"order_id": "PO001", "status": status},
                  {"order_id": "PO002", "status": "PENDING"}]
        return approve_or_cancel_order(orders, "PO001", action, user_role)

    # branches: action is approve -> True, every error -> False
    def test_approve(self):
        ok, result = self.run_action("PENDING", "approve", "manager")
        self.assertTrue(ok)
        self.assertEqual(result["status"], "APPROVED")

    # branches: action is approve -> False, manager needed -> False
    def test_cancel(self):
        ok, result = self.run_action("PENDING", "cancel", "staff")
        self.assertTrue(ok)
        self.assertEqual(result["status"], "CANCELLED")

    # branch: order is None -> True
    def test_order_not_found(self):
        ok, result = approve_or_cancel_order([], "PO001", "cancel", "staff")
        self.assertFalse(ok)
        self.assertEqual(result, "Order not found")

    # branch: wrong action -> True
    def test_wrong_action(self):
        ok, result = self.run_action("PENDING", "edit", "manager")
        self.assertFalse(ok)
        self.assertEqual(result, "Action must be approve or cancel")

    # branch: order is CANCELLED -> True
    def test_cancelled(self):
        ok, result = self.run_action("CANCELLED", "cancel", "manager")
        self.assertFalse(ok)
        self.assertEqual(result, "Order is already cancelled")

    # branch: order is RECEIVED -> True
    def test_received(self):
        ok, result = self.run_action("RECEIVED", "approve", "manager")
        self.assertFalse(ok)
        self.assertEqual(result, "Order has already been received")

    # branch: approve and not a manager -> True
    def test_approve_not_manager(self):
        ok, result = self.run_action("PENDING", "approve", "staff")
        self.assertFalse(ok)
        self.assertEqual(result, "Only managers can approve orders")

    # branch: approve and already APPROVED -> True
    def test_approve_again(self):
        ok, result = self.run_action("APPROVED", "approve", "manager")
        self.assertFalse(ok)
        self.assertEqual(result, "Order is already approved")

    # branch: cancel an APPROVED order and not a manager -> True
    def test_cancel_not_manager(self):
        ok, result = self.run_action("APPROVED", "cancel", "staff")
        self.assertFalse(ok)
        self.assertEqual(result, "Only managers can cancel approved orders")


if __name__ == "__main__":
    unittest.main()
