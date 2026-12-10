"""Validation and batching rules for broadcasts (stdlib only).
Telegram limits: 4096 chars per text message, 1024 per photo caption, about 30 messages/second overall."""
from dataclasses import dataclass
from urllib.parse import urlsplit

MAX_TEXT = 4096
MAX_CAPTION = 1024
MAX_URL = 512
MAX_BUTTONS = 5
MAX_BUTTON_TEXT = 64
BATCH_SIZE = 25
BATCH_INTERVAL_SECONDS = 1.0
MAX_RETRIES_PER_MESSAGE = 3


class BroadcastValidationError(ValueError):
    pass


@dataclass(frozen=True)
class Button:
    text: str
    url: str


def validate_https_url(url: str, field: str = "URL") -> str:
    if not isinstance(url, str):
        raise BroadcastValidationError(f"{field} matn bo'lishi kerak")
    value = url.strip()
    if not value or len(value) > MAX_URL:
        raise BroadcastValidationError(f"{field} bo'sh yoki juda uzun")
    if any(c.isspace() for c in value):
        raise BroadcastValidationError(f"{field} bo'shliq saqlay olmaydi")
    parts = urlsplit(value)
    if parts.scheme != "https" or not parts.netloc or "@" in parts.netloc:
        raise BroadcastValidationError(f"{field} https:// bilan boshlanishi kerak")
    return value


def validate_buttons(raw: list) -> list[Button]:
    if not isinstance(raw, list):
        raise BroadcastValidationError("Tugmalar ro'yxat bo'lishi kerak")
    if len(raw) > MAX_BUTTONS:
        raise BroadcastValidationError(f"Ko'pi bilan {MAX_BUTTONS} ta tugma")
    buttons = []
    for item in raw:
        if not isinstance(item, dict):
            raise BroadcastValidationError("Tugma noto'g'ri formatda")
        text = str(item.get("text", "")).strip()
        if not text or len(text) > MAX_BUTTON_TEXT:
            raise BroadcastValidationError(f"Tugma matni 1–{MAX_BUTTON_TEXT} belgi bo'lishi kerak")
        buttons.append(Button(text=text, url=validate_https_url(item.get("url", ""), "Tugma havolasi")))
    return buttons


def validate_content(text: str | None, image_url: str | None, buttons: list) -> tuple[str, str | None, list[Button]]:
    body = (text or "").strip()
    if not body:
        raise BroadcastValidationError("Xabar matni bo'sh bo'lmasligi kerak")
    image = validate_https_url(image_url, "Rasm havolasi") if image_url else None
    limit = MAX_CAPTION if image else MAX_TEXT
    if len(body) > limit:
        raise BroadcastValidationError(f"Xabar {limit} belgidan oshmasligi kerak")
    return body, image, validate_buttons(buttons or [])


def chunk(items: list, size: int = BATCH_SIZE) -> list[list]:
    if size < 1:
        raise ValueError("batch size must be positive")
    return [items[i:i + size] for i in range(0, len(items), size)]


def retry_delay_from_response(status: int, body: dict | None, default: int = 5) -> int | None:
    """Returns seconds to wait before retrying a 429, or None when the error is not retryable."""
    if status != 429:
        return None
    params = (body or {}).get("parameters") if isinstance(body, dict) else None
    if isinstance(params, dict) and isinstance(params.get("retry_after"), int) and params["retry_after"] > 0:
        return min(params["retry_after"], 300)
    return default
