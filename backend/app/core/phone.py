"""Phone number normalization (E.164, +998 Uzbekistan support), Telegram contact verification,
hashing for duplicate detection/search, and registration rate limiting (stdlib only)."""
from __future__ import annotations

import hashlib
import hmac
import re
import time
from collections import defaultdict

_E164_RE = re.compile(r"^\+[1-9]\d{6,14}$")
_UZ_LOCAL_RE = re.compile(r"^998\d{9}$")
_UZ_9_DIGIT_RE = re.compile(r"^(9\d|33|55|77|88|20|50)\d{7}$")


class PhoneValidationError(ValueError):
    """Raised when a phone number or Telegram contact is invalid."""


def normalize_phone_e164(raw: str | None) -> str:
    """Normalize a phone number to international E.164 format (+998XXXXXXXXX for UZ).
    Raises PhoneValidationError if invalid."""
    if not raw or not isinstance(raw, str):
        raise PhoneValidationError("Telefon raqami bo'sh bo'lishi mumkin emas.")
    cleaned = re.sub(r"[\s\-\(\)\.]", "", raw.strip())
    if cleaned.startswith("00"):
        cleaned = "+" + cleaned[2:]
    if not cleaned.startswith("+"):
        if _UZ_LOCAL_RE.match(cleaned):
            cleaned = "+" + cleaned
        elif _UZ_9_DIGIT_RE.match(cleaned):
            cleaned = "+998" + cleaned
        elif cleaned.isdigit() and 7 <= len(cleaned) <= 15:
            cleaned = "+" + cleaned
        else:
            raise PhoneValidationError("Telefon raqami noto'g'ri formatda.")

    # Strict Uzbekistan (+998) length check: +998 + 9 digits = 13 chars
    if cleaned.startswith("+998") and len(cleaned) != 13:
        raise PhoneValidationError("O'zbekiston telefon raqami +998XXXXXXXXX formatida bo'lishi kerak.")

    if not _E164_RE.match(cleaned):
        raise PhoneValidationError("Telefon raqami yaroqsiz. Xalqaro formatda yuboring.")
    return cleaned


def verify_telegram_contact(contact_user_id: int | None, sender_user_id: int | None) -> None:
    """Ensure the shared Telegram contact belongs to the message sender."""
    if sender_user_id is None or contact_user_id is None or contact_user_id != sender_user_id:
        raise PhoneValidationError(
            "Faqat o'zingizning Telegram raqamingizni yuborishingiz mumkin."
        )


def hash_phone(normalized_e164: str, secret: str = "") -> str:
    """Deterministic keyed hash for duplicate prevention and exact-match admin search."""
    if secret:
        return hmac.new(secret.encode("utf-8"), normalized_e164.encode("utf-8"), hashlib.sha256).hexdigest()
    return hashlib.sha256(normalized_e164.encode("utf-8")).hexdigest()


class RegistrationRateLimiter:
    """Simple in-memory sliding-window rate limiter for registration attempts."""

    def __init__(self, max_attempts: int = 5, window_seconds: int = 300) -> None:
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self._attempts: dict[int, list[float]] = defaultdict(list)

    def check_and_record(self, telegram_id: int, now: float | None = None) -> bool:
        ts = now if now is not None else time.monotonic()
        cutoff = ts - self.window_seconds
        recent = [t for t in self._attempts[telegram_id] if t > cutoff]
        if len(recent) >= self.max_attempts:
            self._attempts[telegram_id] = recent
            return False
        recent.append(ts)
        self._attempts[telegram_id] = recent
        return True
