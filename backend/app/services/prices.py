"""Live CS2 prices from Skinport and USD/UZS from the Central Bank of Uzbekistan."""
from __future__ import annotations

import asyncio
import logging
import json
import os
import time
import hashlib
import re
from datetime import datetime, timezone
from dataclasses import dataclass

import httpx
from redis.asyncio import Redis

log = logging.getLogger("abudrop.prices")

SKINPORT_ITEMS_URL = os.getenv(
    "SKINPORT_ITEMS_URL",
    "https://api.skinport.com/v1/items?app_id=730&currency=USD&tradable=true",
)
CBU_RATES_URL = os.getenv(
    "CBU_RATES_URL",
    "https://cbu.uz/uz/arkhiv-kursov-valyut/json/",
)
CACHE_TTL_SECONDS = int(os.getenv("PRICING_CACHE_TTL_SECONDS", "330"))
RETRY_AFTER_SECONDS = int(os.getenv("PRICING_RETRY_AFTER_SECONDS", "300"))
REDIS_URL = os.getenv("REDIS_URL", "")

_cache: dict[str, float] = {}
_cache_expires_at: float = 0.0
_fx_rate: float | None = None
_fx_synced_at: datetime | None = None
_price_synced_at: datetime | None = None
_items_count = 0
_status = "not_fetched"
_last_error: str | None = None
_last_attempt_at: datetime | None = None
_lock = asyncio.Lock()
_lookup_cache: dict[str, tuple[float, float]] = {}
_lookup_lock = asyncio.Lock()
_skinport_blocked_until: float = 0.0
_steam_blocked_until: float = 0.0
STEAM_PRICE_URL = os.getenv(
    "STEAM_PRICE_OVERVIEW_URL",
    "https://steamcommunity.com/market/priceoverview/",
)


@dataclass(frozen=True)
class PriceState:
    provider: str
    status: str
    configured: bool
    items_count: int
    price_synced_at: datetime | None
    fx_provider: str
    fx_rate_uzs: float | None
    fx_synced_at: datetime | None
    last_attempt_at: datetime | None
    last_error: str | None


def _positive_number(value: object) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, str):
        try:
            value = float(value.replace(",", ".").strip())
        except ValueError:
            return None
    if isinstance(value, (int, float)):
        number = float(value)
        return number if number > 0 else None
    return None


def _now() -> datetime:
    return datetime.now(timezone.utc)


async def _read_redis_price_cache() -> tuple[dict[str, float], datetime | None, float | None, datetime | None] | None:
    if not REDIS_URL:
        return None
    redis = Redis.from_url(REDIS_URL, decode_responses=True)
    try:
        raw = await redis.get("abudrop:pricing:skinport:v1")
        if not raw:
            return None
        data = json.loads(raw)
        prices = data.get("prices")
        if not isinstance(prices, dict):
            return None
        price_synced_at = datetime.fromisoformat(data["price_synced_at"]) if data.get("price_synced_at") else None
        fx_rate = _positive_number(data.get("fx_rate_uzs"))
        fx_synced_at = datetime.fromisoformat(data["fx_synced_at"]) if data.get("fx_synced_at") else None
        return {str(k): float(v) for k, v in prices.items() if _positive_number(v) is not None}, price_synced_at, fx_rate, fx_synced_at
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        log.warning("Ignoring invalid Redis price snapshot: %s", exc)
        return None
    finally:
        await redis.aclose()


async def _write_redis_price_cache(prices: dict[str, float]) -> None:
    if not REDIS_URL:
        return
    redis = Redis.from_url(REDIS_URL, decode_responses=True)
    try:
        payload = {
            "prices": prices,
            "price_synced_at": _price_synced_at.isoformat() if _price_synced_at else None,
            "fx_rate_uzs": _fx_rate,
            "fx_synced_at": _fx_synced_at.isoformat() if _fx_synced_at else None,
        }
        await redis.set("abudrop:pricing:skinport:v1", json.dumps(payload), ex=CACHE_TTL_SECONDS * 3)
    except Exception as exc:
        log.warning("Failed to write Redis price cache: %s", exc)
    finally:
        await redis.aclose()


def _parse_skinport_items(items: object) -> dict[str, float]:
    if not isinstance(items, list):
        raise ValueError(f"Skinport: expected a JSON array, got {type(items).__name__}")
    prices: dict[str, float] = {}
    for item in items:
        if not isinstance(item, dict):
            continue
        name = item.get("market_hash_name")
        if not isinstance(name, str) or not name.strip():
            continue
        quantity = item.get("quantity")
        if isinstance(quantity, int) and quantity <= 0:
            continue
        price = _positive_number(item.get("min_price"))
        if price is None:
            price = _positive_number(item.get("median_price"))
        if price is not None:
            prices[name.strip()] = price
    return prices


def _parse_cbu_usd(items: object) -> float:
    if not isinstance(items, list):
        raise ValueError(f"CBU: expected a JSON array, got {type(items).__name__}")
    for item in items:
        if not isinstance(item, dict) or item.get("Ccy") != "USD":
            continue
        nominal = _positive_number(item.get("Nominal"))
        rate = _positive_number(item.get("Rate"))
        if nominal is not None and rate is not None:
            return rate / nominal
    raise ValueError("CBU: USD rate missing from response")


async def _refresh_cache() -> dict[str, float]:
    global _cache, _cache_expires_at, _fx_rate, _fx_synced_at
    global _price_synced_at, _items_count, _status, _last_error, _last_attempt_at
    async with _lock:
        global _skinport_blocked_until
        if _cache and time.monotonic() < _cache_expires_at:
            return _cache
        if time.monotonic() < _skinport_blocked_until:
            return _cache
        if not _cache:
            redis_snapshot = await _read_redis_price_cache()
            if redis_snapshot:
                redis_prices, redis_price_synced, redis_fx, redis_fx_synced = redis_snapshot
                if redis_prices:
                    _cache = redis_prices
                    _price_synced_at = redis_price_synced
                    _fx_rate = redis_fx
                    _fx_synced_at = redis_fx_synced
                    _items_count = len(redis_prices)
                    _cache_expires_at = time.monotonic() + CACHE_TTL_SECONDS
                    _status = "cache"
                    _last_error = None
                    return _cache
        _last_attempt_at = _now()
        fx_error: Exception | None = None
        try:
            async with httpx.AsyncClient(timeout=15.0) as fx_client:
                fx_response = await fx_client.get(CBU_RATES_URL, headers={"Accept": "application/json"})
                fx_response.raise_for_status()
                _fx_rate = _parse_cbu_usd(fx_response.json())
                _fx_synced_at = _now()
        except Exception as exc:
            fx_error = exc
            log.warning("Failed to fetch CBU USD exchange rate: %s", exc)

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                skinport_response = await client.get(
                    SKINPORT_ITEMS_URL,
                    headers={"Accept-Encoding": "br", "Accept": "application/json"},
                )
                if skinport_response.status_code == 429:
                    retry_after = skinport_response.headers.get("Retry-After")
                    try:
                        wait_seconds = max(330, int(retry_after or "330"))
                    except ValueError:
                        wait_seconds = 330
                    _skinport_blocked_until = time.monotonic() + wait_seconds
                    raise httpx.HTTPStatusError(
                        "Skinport rate limit exceeded",
                        request=skinport_response.request,
                        response=skinport_response,
                    )
                skinport_response.raise_for_status()
                new_map = _parse_skinport_items(skinport_response.json())
                if not new_map:
                    raise ValueError("Skinport returned no usable positive prices")
            _cache = new_map
            _items_count = len(new_map)
            _price_synced_at = _now()
            _cache_expires_at = time.monotonic() + CACHE_TTL_SECONDS
            _status = "online" if fx_error is None else "partial"
            _last_error = f"CBU FX fetch failed: {fx_error}" if fx_error else None
            await _write_redis_price_cache(new_map)
            log.info("Loaded %d live prices from Skinport; FX %s", len(new_map), "ok" if fx_error is None else "failed")
        except Exception as exc:
            if isinstance(exc, httpx.HTTPStatusError) and exc.response is not None and exc.response.status_code == 429:
                _status = "rate_limited"
                _last_error = "Skinport rate limit exceeded (429)"
            else:
                _status = "error"
                _last_error = str(exc)
            log.warning("Failed to fetch Skinport prices: %s", exc)
            _cache_expires_at = time.monotonic() + RETRY_AFTER_SECONDS
        return _cache


async def get_price_map() -> dict[str, float]:
    if _cache and time.monotonic() < _cache_expires_at:
        return _cache
    return await _refresh_cache()


def get_fx_rate() -> float | None:
    return _fx_rate


def get_price_status() -> PriceState:
    return PriceState(
        provider="skinport",
        status=_status,
        configured=bool(SKINPORT_ITEMS_URL),
        items_count=_items_count,
        price_synced_at=_price_synced_at,
        fx_provider="cbu.uz",
        fx_rate_uzs=_fx_rate,
        fx_synced_at=_fx_synced_at,
        last_attempt_at=_last_attempt_at,
        last_error=_last_error,
    )


def build_market_hash_name(name: str, stattrak: bool = False, souvenir: bool = False) -> str:
    if stattrak and not name.startswith("StatTrak™ ") and not name.startswith("StatTrak "):
        return f"StatTrak™ {name}"
    if souvenir and not name.startswith("Souvenir "):
        return f"Souvenir {name}"
    return name


def lookup_price(price_map: dict[str, float], name: str, stattrak: bool = False, souvenir: bool = False) -> float | None:
    market_hash_name = build_market_hash_name(name, stattrak, souvenir)
    if market_hash_name in price_map:
        return price_map[market_hash_name]
    if name in price_map:
        return price_map[name]
    return None


def _parse_usd_price(value: object) -> float | None:
    if not isinstance(value, str):
        return None
    match = re.search(r"(?:USD\s*)?\$?\s*([0-9][0-9,.]*)", value.strip(), re.IGNORECASE)
    if not match:
        return None
    try:
        number = float(match.group(1).replace(",", ""))
    except ValueError:
        return None
    return number if number > 0 else None


async def lookup_steam_price(market_hash_name: str) -> float | None:
    global _status, _last_error, _last_attempt_at, _items_count, _steam_blocked_until
    cached = _lookup_cache.get(market_hash_name)
    if cached:
        price, expires_at = cached
        if time.monotonic() < expires_at:
            return price
        _lookup_cache.pop(market_hash_name, None)

    if time.monotonic() < _steam_blocked_until:
        return None

    if not REDIS_URL:
        redis = None
    else:
        redis = Redis.from_url(REDIS_URL, decode_responses=True)
    redis_key = "abudrop:pricing:steam:" + hashlib.sha256(market_hash_name.encode("utf-8")).hexdigest()
    try:
        if redis:
            raw = await redis.get(redis_key)
            if raw:
                data = json.loads(raw)
                price = _positive_number(data.get("price_usd"))
                if price is not None:
                    _lookup_cache[market_hash_name] = (price, time.monotonic() + CACHE_TTL_SECONDS)
                    return price
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        log.warning("Ignoring invalid Steam price Redis cache for %s: %s", market_hash_name, exc)
    finally:
        if redis:
            await redis.aclose()

    async with _lookup_lock:
        _last_attempt_at = _now()
        try:
            async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
                response = await client.get(
                    STEAM_PRICE_URL,
                    params={"appid": 730, "currency": 1, "market_hash_name": market_hash_name},
                    headers={"Accept": "application/json", "User-Agent": "ABUDROP/1.0"},
                )
            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After")
                try:
                    wait_seconds = max(330, int(retry_after or "330"))
                except ValueError:
                    wait_seconds = 330
                _steam_blocked_until = time.monotonic() + wait_seconds
                _status = "rate_limited"
                _last_error = "Steam Community and/or Skinport rate limit exceeded (429)"
                log.warning("Steam price lookup rate limited for %s", market_hash_name)
                return None
            response.raise_for_status()
            data = response.json()
            if not isinstance(data, dict) or data.get("success") is not True:
                _last_error = "Steam Community returned success=false"
                return None
            price = _parse_usd_price(data.get("lowest_price"))
            if price is None:
                price = _parse_usd_price(data.get("median_price"))
            if price is None:
                _last_error = "Steam Community returned no usable USD price"
                return None

            _lookup_cache[market_hash_name] = (price, time.monotonic() + CACHE_TTL_SECONDS)
            _items_count = max(_items_count, 1)
            _status = "partial"
            _last_error = None
            if REDIS_URL:
                cache_redis = Redis.from_url(REDIS_URL, decode_responses=True)
                try:
                    await cache_redis.set(
                        redis_key,
                        json.dumps({"price_usd": price, "synced_at": _now().isoformat()}),
                        ex=CACHE_TTL_SECONDS * 3,
                    )
                finally:
                    await cache_redis.aclose()
            return price
        except Exception as exc:
            _status = "error"
            _last_error = f"Steam Community lookup failed: {exc}"
            log.warning("Steam price lookup failed for %s: %s", market_hash_name, exc)
            return None
