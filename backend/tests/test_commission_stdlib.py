"""Stdlib unit tests for Decimal commission calculation and Super Admin authorization."""
import unittest
from decimal import Decimal

from app.core.commission import calculate_commission
from app.core.permissions import Role, role_has


class TestCommission(unittest.TestCase):
    def test_default_five_percent(self):
        b = calculate_commission(Decimal("100.00"))
        self.assertEqual(b.gross_amount, Decimal("100.00"))
        self.assertEqual(b.commission_rate, Decimal("5.00"))
        self.assertEqual(b.commission_amount, Decimal("5.00"))
        self.assertEqual(b.seller_net_amount, Decimal("95.00"))

    def test_decimal_precision_rounding(self):
        b = calculate_commission(Decimal("19.99"), Decimal("5.00"))
        self.assertEqual(b.commission_amount, Decimal("1.00"))
        self.assertEqual(b.seller_net_amount, Decimal("18.99"))

    def test_min_and_max_caps(self):
        b_min = calculate_commission(Decimal("5.00"), Decimal("5.00"), min_commission=Decimal("1.00"))
        self.assertEqual(b_min.commission_amount, Decimal("1.00"))
        self.assertEqual(b_min.seller_net_amount, Decimal("4.00"))

        b_max = calculate_commission(Decimal("1000.00"), Decimal("5.00"), max_commission=Decimal("25.00"))
        self.assertEqual(b_max.commission_amount, Decimal("25.00"))
        self.assertEqual(b_max.seller_net_amount, Decimal("975.00"))

    def test_disabled_commission(self):
        b = calculate_commission(Decimal("100.00"), Decimal("5.00"), enabled=False)
        self.assertEqual(b.commission_amount, Decimal("0.00"))
        self.assertEqual(b.seller_net_amount, Decimal("100.00"))

    def test_super_admin_only_commission_manage(self):
        self.assertTrue(role_has(Role.SUPER_ADMIN, "admins:manage"))
        self.assertFalse(role_has(Role.ADMIN, "admins:manage"))
        self.assertFalse(role_has(Role.MODERATOR, "admins:manage"))


if __name__ == "__main__":
    unittest.main()
