"""Stdlib tests for admin permission and broadcast rules. Run: python -m tests.test_admin_rules_stdlib"""
import unittest

from app.core.broadcast_rules import (BATCH_SIZE, BroadcastValidationError, chunk, retry_delay_from_response,
                                      validate_content, validate_https_url)
from app.core.permissions import (PermissionDenied, Role, check_block_target, check_grant, parse_role,
                                  permissions_for, role_has, token_revoked, validate_block_reason,
                                  would_leave_no_super_admin)


class RoleMatrixTests(unittest.TestCase):
    def test_super_admin_has_everything(self):
        self.assertEqual(
            permissions_for(Role.SUPER_ADMIN),
            [
                "admins:manage", "admins:view", "audit:view", "broadcast:send",
                "analytics:view",
                "catalog:create", "catalog:delete", "catalog:update", "catalog:view",
                "finance:manage", "finance:view", "orders:manage", "orders:view",
                "refunds:approve", "security:view", "settings:manage", "settings:view",
                "users:block", "users:view", "users:view_phone",
            ],
        )

    def test_admin_cannot_manage_admins(self):
        self.assertTrue(role_has(Role.ADMIN, "broadcast:send"))
        self.assertFalse(role_has(Role.ADMIN, "admins:manage"))

    def test_moderator_cannot_broadcast_but_can_block(self):
        self.assertFalse(role_has(Role.MODERATOR, "broadcast:send"))
        self.assertTrue(role_has(Role.MODERATOR, "users:block"))

    def test_support_and_accountant_roles(self):
        self.assertTrue(role_has(Role.SUPPORT, "orders:manage"))
        self.assertFalse(role_has(Role.SUPPORT, "finance:manage"))
        self.assertTrue(role_has(Role.ACCOUNTANT, "finance:manage"))
        self.assertTrue(role_has(Role.ACCOUNTANT, "refunds:approve"))

    def test_no_role_has_nothing(self):
        self.assertEqual(permissions_for(None), [])
        self.assertFalse(role_has(None, "users:view"))

    def test_unknown_permission_fails_closed(self):
        with self.assertRaises(KeyError):
            role_has(Role.SUPER_ADMIN, "does:not_exist")

    def test_parse_role(self):
        self.assertEqual(parse_role("moderator"), Role.MODERATOR)
        with self.assertRaises(ValueError):
            parse_role("owner")


class GrantRuleTests(unittest.TestCase):
    def test_only_super_admin_grants(self):
        for role in (Role.ADMIN, Role.MODERATOR, None):
            with self.assertRaises(PermissionDenied):
                check_grant(role, actor_user_id=1, target_user_id=2)

    def test_super_admin_grants_others(self):
        check_grant(Role.SUPER_ADMIN, actor_user_id=1, target_user_id=2)

    def test_self_grant_denied_even_for_super_admin(self):
        with self.assertRaisesRegex(PermissionDenied, "O'zingizning"):
            check_grant(Role.SUPER_ADMIN, actor_user_id=1, target_user_id=1)


class LastSuperAdminTests(unittest.TestCase):
    def test_removing_last_super_admin_blocked(self):
        self.assertTrue(would_leave_no_super_admin(1, True, None, False))  # deactivate
        self.assertTrue(would_leave_no_super_admin(1, True, Role.ADMIN, None))  # demote

    def test_removing_one_of_two_allowed(self):
        self.assertFalse(would_leave_no_super_admin(2, True, Role.ADMIN, None))
        self.assertFalse(would_leave_no_super_admin(2, True, None, False))

    def test_non_super_target_never_blocked(self):
        self.assertFalse(would_leave_no_super_admin(1, False, Role.MODERATOR, False))

    def test_keeping_super_admin_allowed(self):
        self.assertFalse(would_leave_no_super_admin(1, True, Role.SUPER_ADMIN, True))


class BlockRuleTests(unittest.TestCase):
    def test_block_requires_permission(self):
        with self.assertRaises(PermissionDenied):
            check_block_target(None, 1, 2, False)

    def test_cannot_block_self(self):
        with self.assertRaisesRegex(PermissionDenied, "O'zingizni"):
            check_block_target(Role.SUPER_ADMIN, 5, 5, False)

    def test_cannot_block_any_admin(self):
        with self.assertRaisesRegex(PermissionDenied, "Admin foydalanuvchini"):
            check_block_target(Role.SUPER_ADMIN, 1, 2, True)

    def test_moderator_can_block_regular_user(self):
        check_block_target(Role.MODERATOR, 1, 2, False)

    def test_reason_required(self):
        for bad in (None, "", "  ", "ab"):
            with self.assertRaises(ValueError):
                validate_block_reason(bad)
        self.assertEqual(validate_block_reason("  spam  "), "spam")
        with self.assertRaises(ValueError):
            validate_block_reason("x" * 301)


class SessionRevocationTests(unittest.TestCase):
    def test_old_session_revoked(self):
        self.assertTrue(token_revoked(token_iat=1000, sessions_valid_after=1001))

    def test_new_session_kept(self):
        self.assertFalse(token_revoked(token_iat=1002, sessions_valid_after=1001))

    def test_no_revocation_timestamp(self):
        self.assertFalse(token_revoked(token_iat=1000, sessions_valid_after=None))


class BroadcastRuleTests(unittest.TestCase):
    def test_https_only(self):
        self.assertEqual(validate_https_url("https://example.com/a"), "https://example.com/a")
        for bad in ("http://example.com", "javascript:alert(1)", "https://", "https://user@evil.com", "https://a b.com"):
            with self.assertRaises(BroadcastValidationError, msg=bad):
                validate_https_url(bad)

    def test_text_limits(self):
        validate_content("x" * 4096, None, [])
        with self.assertRaises(BroadcastValidationError):
            validate_content("x" * 4097, None, [])

    def test_caption_limit_when_image(self):
        with self.assertRaises(BroadcastValidationError):
            validate_content("x" * 1025, "https://cdn.example.com/a.png", [])
        validate_content("x" * 1024, "https://cdn.example.com/a.png", [])

    def test_empty_text_rejected(self):
        with self.assertRaises(BroadcastValidationError):
            validate_content("   ", None, [])

    def test_buttons_validated(self):
        _, _, buttons = validate_content("hi", None, [{"text": "Ochish", "url": "https://abudrop.example/market"}])
        self.assertEqual(buttons[0].text, "Ochish")
        with self.assertRaises(BroadcastValidationError):
            validate_content("hi", None, [{"text": "x", "url": "http://insecure"}])
        with self.assertRaises(BroadcastValidationError):
            validate_content("hi", None, [{"text": "", "url": "https://a.example"}])
        with self.assertRaises(BroadcastValidationError):
            validate_content("hi", None, [{"text": "t", "url": "https://a.example"}] * 6)

    def test_chunking(self):
        self.assertEqual(chunk(list(range(60))), [list(range(25)), list(range(25, 50)), list(range(50, 60))])
        self.assertEqual(chunk([], BATCH_SIZE), [])
        with self.assertRaises(ValueError):
            chunk([1], 0)

    def test_retry_after_honoured_and_capped(self):
        self.assertEqual(retry_delay_from_response(429, {"parameters": {"retry_after": 7}}), 7)
        self.assertEqual(retry_delay_from_response(429, {"parameters": {"retry_after": 99999}}), 300)
        self.assertEqual(retry_delay_from_response(429, None), 5)

    def test_non_429_not_retryable(self):
        self.assertIsNone(retry_delay_from_response(403, {}))
        self.assertIsNone(retry_delay_from_response(500, None))


if __name__ == "__main__":
    unittest.main(verbosity=2)
