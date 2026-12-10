"""Admin roles and permission rules (stdlib only, so they can be unit tested without the web stack).
Every API endpoint must call one of these checks on the server. Frontend checks are cosmetic only."""
from enum import Enum


class Role(str, Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    MODERATOR = "moderator"
    SUPPORT = "support"
    ACCOUNTANT = "accountant"

ROLE_LABELS = {
    Role.SUPER_ADMIN: "Super Admin",
    Role.ADMIN: "Admin",
    Role.MODERATOR: "Moderator",
    Role.SUPPORT: "Support",
    Role.ACCOUNTANT: "Accountant",
}

PERMISSIONS: dict[str, frozenset[Role]] = {
    "broadcast:send": frozenset({Role.SUPER_ADMIN, Role.ADMIN}),
    "admins:view": frozenset({Role.SUPER_ADMIN, Role.ADMIN, Role.MODERATOR}),
    "admins:manage": frozenset({Role.SUPER_ADMIN}),
    "users:view": frozenset({Role.SUPER_ADMIN, Role.ADMIN, Role.MODERATOR}),
    "users:view_phone": frozenset({Role.SUPER_ADMIN, Role.ADMIN}),
    "users:block": frozenset({Role.SUPER_ADMIN, Role.ADMIN, Role.MODERATOR}),
    "audit:view": frozenset({Role.SUPER_ADMIN, Role.ADMIN, Role.MODERATOR}),
    "catalog:view": frozenset({Role.SUPER_ADMIN, Role.ADMIN, Role.MODERATOR, Role.SUPPORT}),
    "catalog:create": frozenset({Role.SUPER_ADMIN, Role.ADMIN}),
    "catalog:update": frozenset({Role.SUPER_ADMIN, Role.ADMIN, Role.MODERATOR}),
    "catalog:delete": frozenset({Role.SUPER_ADMIN, Role.ADMIN}),
    "orders:view": frozenset({Role.SUPER_ADMIN, Role.ADMIN, Role.MODERATOR, Role.SUPPORT, Role.ACCOUNTANT}),
    "orders:manage": frozenset({Role.SUPER_ADMIN, Role.ADMIN, Role.SUPPORT}),
    "refunds:approve": frozenset({Role.SUPER_ADMIN, Role.ADMIN, Role.ACCOUNTANT}),
    "finance:view": frozenset({Role.SUPER_ADMIN, Role.ADMIN, Role.ACCOUNTANT}),
    "finance:manage": frozenset({Role.SUPER_ADMIN, Role.ADMIN, Role.ACCOUNTANT}),
    "security:view": frozenset({Role.SUPER_ADMIN, Role.ADMIN, Role.MODERATOR}),
    "settings:view": frozenset({Role.SUPER_ADMIN, Role.ADMIN, Role.MODERATOR, Role.SUPPORT, Role.ACCOUNTANT}),
    "settings:manage": frozenset({Role.SUPER_ADMIN}),
    "analytics:view": frozenset({Role.SUPER_ADMIN, Role.ADMIN, Role.MODERATOR, Role.SUPPORT, Role.ACCOUNTANT}),
}


class PermissionDenied(Exception):
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


def parse_role(value: str) -> Role:
    try:
        return Role(value)
    except ValueError as exc:
        raise ValueError("Noto'g'ri rol") from exc


def role_has(role: Role | None, permission: str) -> bool:
    if role is None:
        return False
    if permission not in PERMISSIONS:
        raise KeyError(f"unknown permission {permission}")  # programming error, fail closed
    return role in PERMISSIONS[permission]


def permissions_for(role: Role | None) -> list[str]:
    return sorted(p for p in PERMISSIONS if role_has(role, p))


def check_grant(actor_role: Role | None, actor_user_id: int, target_user_id: int) -> None:
    """Only a Super Admin may add admins or change roles, and never their own."""
    if actor_role != Role.SUPER_ADMIN:
        raise PermissionDenied("Faqat Super Admin admin qo'sha oladi yoki rol o'zgartira oladi")
    if actor_user_id == target_user_id:
        raise PermissionDenied("O'zingizning admin huquqlaringizni o'zgartira olmaysiz")


def check_block_target(actor_role: Role | None, actor_user_id: int, target_user_id: int, target_is_admin: bool) -> None:
    if not role_has(actor_role, "users:block"):
        raise PermissionDenied("Foydalanuvchini bloklash huquqi yo'q")
    if actor_user_id == target_user_id:
        raise PermissionDenied("O'zingizni bloklay olmaysiz")
    if target_is_admin:
        raise PermissionDenied("Admin foydalanuvchini bloklab bo'lmaydi. Avval adminlikdan chiqaring")


def would_leave_no_super_admin(
    active_super_admins: int,
    target_is_active_super_admin: bool,
    new_role: Role | None,
    new_active: bool | None,
) -> bool:
    """True if applying the change removes the last active Super Admin."""
    if not target_is_active_super_admin:
        return False
    still_super = (new_role is None or new_role == Role.SUPER_ADMIN) and (new_active is None or new_active)
    return (not still_super) and active_super_admins <= 1


BLOCK_REASON_MIN = 3
BLOCK_REASON_MAX = 300


def validate_block_reason(reason: str | None) -> str:
    text = (reason or "").strip()
    if len(text) < BLOCK_REASON_MIN:
        raise ValueError(f"Sabab kamida {BLOCK_REASON_MIN} belgidan iborat bo'lishi kerak")
    if len(text) > BLOCK_REASON_MAX:
        raise ValueError(f"Sabab {BLOCK_REASON_MAX} belgidan oshmasligi kerak")
    return text


def token_revoked(token_iat: int, sessions_valid_after: int | None) -> bool:
    """Sessions issued before the revocation time are rejected."""
    return sessions_valid_after is not None and token_iat < sessions_valid_after
