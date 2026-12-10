"""Steam trade offer URL validation. A valid-looking URL does NOT guarantee a successful trade."""
import re

TRADE_URL_RE = re.compile(
    r"^https://steamcommunity\.com/tradeoffer/new/\?partner=(\d{1,12})&token=([A-Za-z0-9_\-]{6,32})$"
)


class TradeUrlError(ValueError):
    pass


def validate_trade_url(raw: str) -> str:
    if not isinstance(raw, str):
        raise TradeUrlError("Trade URL matn bo'lishi kerak")
    url = raw.strip()
    if len(url) > 300:
        raise TradeUrlError("Trade URL juda uzun")
    if not TRADE_URL_RE.match(url):
        raise TradeUrlError(
            "Trade URL formati noto'g'ri. Steam Trade URL https://steamcommunity.com/tradeoffer/new/?partner=...&token=... ko'rinishida bo'lishi kerak."
        )
    return url


def mask_trade_url(url: str) -> str:
    m = TRADE_URL_RE.match(url)
    if not m:
        return "***"
    return f"partner={m.group(1)} token=…{m.group(2)[-4:]}"
