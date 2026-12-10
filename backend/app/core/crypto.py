"""Encryption at rest for Trade URLs using Fernet (AES-128-CBC + HMAC, from the `cryptography` package).
Key comes from TRADE_URL_ENCRYPTION_KEY (generate with: python -c "from cryptography.fernet import Fernet;print(Fernet.generate_key().decode())")."""


class CryptoError(RuntimeError):
    pass


def _fernet(key: str):
    try:
        from cryptography.fernet import Fernet
    except ImportError as exc:  # pragma: no cover - environment dependent
        raise CryptoError("cryptography package is not installed") from exc
    if not key:
        raise CryptoError("TRADE_URL_ENCRYPTION_KEY is not set")
    try:
        return Fernet(key.encode("ascii"))
    except (ValueError, TypeError) as exc:
        raise CryptoError("TRADE_URL_ENCRYPTION_KEY is not a valid Fernet key") from exc


def encrypt_text(plain: str, key: str) -> str:
    return _fernet(key).encrypt(plain.encode("utf-8")).decode("ascii")


def decrypt_text(token: str, key: str) -> str:
    from cryptography.fernet import InvalidToken

    try:
        return _fernet(key).decrypt(token.encode("ascii")).decode("utf-8")
    except InvalidToken as exc:
        raise CryptoError("stored value cannot be decrypted with the current key") from exc
