"""Stdlib unit tests for phone registration validation, contact ownership, hashing, rate limiting, and permissions."""
import unittest

from app.core.permissions import Role, role_has
from app.core.phone import (
    PhoneValidationError,
    RegistrationRateLimiter,
    hash_phone,
    normalize_phone_e164,
    verify_telegram_contact,
)


class TestPhoneRegistration(unittest.TestCase):
    def test_uzbekistan_normalization(self):
        self.assertEqual(normalize_phone_e164("+998901234567"), "+998901234567")
        self.assertEqual(normalize_phone_e164("998901234567"), "+998901234567")
        self.assertEqual(normalize_phone_e164("901234567"), "+998901234567")
        self.assertEqual(normalize_phone_e164("+998 (90) 123-45-67"), "+998901234567")

    def test_invalid_phone_rejected(self):
        for bad in ["", "123", "+99890123", "+99890123456789", "abc", "+0123456789"]:
            with self.assertRaises(PhoneValidationError):
                normalize_phone_e164(bad)

    def test_contact_ownership_verification(self):
        verify_telegram_contact(12345, 12345)
        with self.assertRaises(PhoneValidationError):
            verify_telegram_contact(99999, 12345)
        with self.assertRaises(PhoneValidationError):
            verify_telegram_contact(None, 12345)

    def test_duplicate_hash_consistency(self):
        h1 = hash_phone("+998901234567", "secret")
        h2 = hash_phone(normalize_phone_e164("901234567"), "secret")
        self.assertEqual(h1, h2)
        self.assertNotEqual(h1, hash_phone("+998901234568", "secret"))

    def test_rate_limiter(self):
        rl = RegistrationRateLimiter(max_attempts=2, window_seconds=60)
        self.assertTrue(rl.check_and_record(1, now=10.0))
        self.assertTrue(rl.check_and_record(1, now=20.0))
        self.assertFalse(rl.check_and_record(1, now=30.0))
        self.assertTrue(rl.check_and_record(1, now=80.0))

    def test_phone_view_permission(self):
        self.assertTrue(role_has(Role.SUPER_ADMIN, "users:view_phone"))
        self.assertTrue(role_has(Role.ADMIN, "users:view_phone"))
        self.assertFalse(role_has(Role.MODERATOR, "users:view_phone"))


if __name__ == "__main__":
    unittest.main()
