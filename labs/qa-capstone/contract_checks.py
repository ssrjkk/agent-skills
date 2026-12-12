"""Extend the checks here. Base expectations on the written training contract."""

import unittest

from order_lifecycle import Action, Order


def make_suite(apply_action: Action) -> unittest.TestSuite:
    class ContractChecks(unittest.TestCase):
        def test_paid_order_can_ship(self) -> None:
            order = Order()
            self.assertTrue(apply_action(order, "pay"))
            self.assertTrue(apply_action(order, "ship"))
            self.assertEqual(order.status, "shipped")

        def test_shipped_order_cannot_be_canceled(self) -> None:
            order = Order()
            self.assertTrue(apply_action(order, "pay"))
            self.assertTrue(apply_action(order, "ship"))
            accepted = apply_action(order, "cancel")
            self.assertEqual((accepted, order.status), (False, "shipped"))

        # Add your own test_* methods to this class. Start each check with a
        # fresh Order and test both the return value and the resulting status.

    return unittest.defaultTestLoader.loadTestsFromTestCase(ContractChecks)
