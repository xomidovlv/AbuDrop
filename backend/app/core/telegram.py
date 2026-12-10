"""Telegram Mini App initData validation (stdlib only).

Algorithm (Telegram WebApp docs):
  secret_key = HMAC_SHA256(key="WebAppData", msg=bot_token)
  data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(params without 'hash'))
  expected_hash = HMAC_SHA256(key=secret_key, msg=data_check_string).hexdigest()
Only the signed payload is trusted. initDataUnsafe must never be used.
"""
import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from urllib.parse import parse_qsl

MAX_INIT_DATA_LENGTH = 4096


class InitDataError(ValueError):
    pass


@dataclass(frozen=True)
class TelegramUser:
    id: int
    username: str | None
    first_name: str | None
    last_name: str | None
    language_code: str | None
    auth_date: int


def validate_init_data(
    init_data: str,
    bot_token: str,
    max_age_seconds: int = 86400,
    now: int | None = None,
) -> TelegramUser:
    if not bot_token:
        raise InitDataError("bot token is not configured")
    if not init_data or len(init_data) > MAX_INIT_DATA_LENGTH:
        raise InitDataError("init data missing or too long")

    pairs = parse_qsl(init_data, keep_blank_values=True, strict_parsing=False)
    params: dict[str, str] = dict(pairs)
    if len(params) != len(pairs):
        raise InitDataError("duplicate keys in init data")

    received_hash = params.pop("hash", None)
    if not received_hash:
        raise InitDataError("hash missing")

    data_check_string = "\n".join(f"{k}={params[k]}" for k in sorted(params))
    secret_key = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    expected = hmac.new(secret_key, data_check_string.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, received_hash.lower()):
        raise InitDataError("invalid signature")

    try:
        auth_date = int(params.get("auth_date", ""))
    except ValueError as exc:
        raise InitDataError("auth_date invalid") from exc
    current = int(time.time()) if now is None else now
    if auth_date > current + 60:
        raise InitDataError("auth_date is in the future")
    if current - auth_date > max_age_seconds:
        raise InitDataError("init data expired")

    try:
        user = json.loads(params.get("user", ""))
    except json.JSONDecodeError as exc:
        raise InitDataError("user payload invalid") from exc
    if not isinstance(user, dict) or not isinstance(user.get("id"), int) or user["id"] <= 0:
        raise InitDataError("user id invalid")

    def _opt(key: str) -> str | None:
        v = user.get(key)
        return v if isinstance(v, str) and v else None

    return TelegramUser(
        id=user["id"],
        username=_opt("username"),
        first_name=_opt("first_name"),
        last_name=_opt("last_name"),
        language_code=_opt("language_code"),
        auth_date=auth_date,
    )
