"""Signed, expiring tokens (stdlib HMAC-SHA256). Each token has a purpose so a
Steam-link state token can never be replayed as an app session, or vice versa."""
import base64
import hashlib
import hmac
import json
import time


class TokenError(ValueError):
    pass


def _b64e(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64d(text: str) -> bytes:
    try:
        return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))
    except ValueError as exc:
        raise TokenError("malformed token") from exc


def _sign(body: str, secret: str) -> str:
    return _b64e(hmac.new(secret.encode("utf-8"), body.encode("ascii"), hashlib.sha256).digest())


def issue_token(subject: int, purpose: str, secret: str, ttl_seconds: int, extra: dict | None = None,
                now: int | None = None) -> str:
    if not secret or len(secret) < 32:
        raise TokenError("secret must be at least 32 characters")
    issued = int(time.time()) if now is None else now
    payload = {"sub": subject, "purpose": purpose, "iat": issued, "exp": issued + ttl_seconds}
    if extra:
        payload["extra"] = extra
    body = _b64e(json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8"))
    return f"{body}.{_sign(body, secret)}"


def verify_token(token: str, purpose: str, secret: str, now: int | None = None) -> dict:
    if not token or token.count(".") != 1 or len(token) > 2048:
        raise TokenError("malformed token")
    body, sig = token.split(".")
    if not hmac.compare_digest(_sign(body, secret), sig):
        raise TokenError("bad signature")
    try:
        payload = json.loads(_b64d(body))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise TokenError("malformed payload") from exc
    if payload.get("purpose") != purpose:
        raise TokenError("wrong token purpose")
    current = int(time.time()) if now is None else now
    if not isinstance(payload.get("exp"), int) or current >= payload["exp"]:
        raise TokenError("token expired")
    if not isinstance(payload.get("sub"), int):
        raise TokenError("subject invalid")
    return payload
