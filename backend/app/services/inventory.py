"""CS2 public inventory fetch with status classification, pagination, and a TTL cache.
Endpoint: https://steamcommunity.com/inventory/{steamid64}/730/2 (Steam Community public inventory).
This endpoint is not an official documented API. Its behaviour is unverified in this build.
Cache is per-process memory; replace with Redis for multi-worker deployments."""
import asyncio
import json
import logging
import re
import time
from dataclasses import dataclass, field

import httpx
from redis.asyncio import Redis

from app.core.steam_inventory import CS2_APP_ID, CS2_CONTEXT_ID, InventoryItem, parse_inventory_page
from app.config import settings

log = logging.getLogger("abudrop.inventory")

INVENTORY_URL = "https://steamcommunity.com/inventory/{steamid}/%d/%s" % (CS2_APP_ID, CS2_CONTEXT_ID)
MAX_PAGES = 20
PAGE_COUNT = 5000

MESSAGES = {
    "ok": "",
    "empty": "Inventaringiz bo'sh yoki CS2 skinlari topilmadi.",
    "private": "Steam inventaringiz ochiq emas. Steam maxfiylik sozlamalaridan inventaringizni Public holatiga o'tkazing.",
    "rate_limited": "Steam so'rovlar chegarasiga yetildi. Bir necha daqiqadan keyin qayta urinib ko'ring.",
    "unavailable": "Steam inventari hozir mavjud emas. Keyinroq qayta urinib ko'ring.",
}


@dataclass
class InventoryResult:
    status: str
    items: list[InventoryItem] = field(default_factory=list)
    fetched_at: float | None = None
    total_inventory_count: int | None = None

    @property
    def message(self) -> str:
        return MESSAGES.get(self.status, MESSAGES["unavailable"])


_cache: dict[str, tuple[float, InventoryResult]] = {}
_lock = asyncio.Lock()
_blocked_until: dict[str, float] = {}


def cache_get(steamid: str, ttl: int) -> InventoryResult | None:
    hit = _cache.get(steamid)
    if hit and time.time() - hit[0] < ttl:
        return hit[1]
    return None


def cache_put(steamid: str, result: "InventoryResult") -> None:
    _cache[steamid] = (time.time(), result)


def cache_drop(steamid: str) -> None:
    _cache.pop(steamid, None)


def _redis_key(steamid: str) -> str:
    return f"abudrop:inventory:{steamid}"


def _serialize_result(result: InventoryResult) -> str:
    items = []
    for item in result.items:
        items.append({
            "asset_id": item.asset_id,
            "class_id": item.class_id,
            "instance_id": item.instance_id,
            "amount": item.amount,
            "name": item.name,
            "market_hash_name": item.market_hash_name,
            "weapon": item.weapon,
            "exterior": item.exterior,
            "rarity": item.rarity,
            "rarity_color": item.rarity_color,
            "icon_url": item.icon_url,
            "inspect_link": item.inspect_link,
            "tradable": item.tradable,
            "marketable": item.marketable,
            "item_type": item.item_type,
            "name_color": item.name_color,
            "tags": item.tags,
        })
    return json.dumps({
        "status": result.status,
        "items": items,
        "fetched_at": result.fetched_at,
        "total_inventory_count": result.total_inventory_count,
    })


def _deserialize_result(payload: str) -> InventoryResult | None:
    try:
        data = json.loads(payload)
        items = [
            InventoryItem(
                asset_id=str(row["asset_id"]),
                class_id=row.get("class_id"),
                instance_id=row.get("instance_id"),
                amount=int(row.get("amount") or 1),
                name=row.get("name"),
                market_hash_name=row.get("market_hash_name"),
                weapon=row.get("weapon"),
                exterior=row.get("exterior"),
                rarity=row.get("rarity"),
                rarity_color=row.get("rarity_color"),
                icon_url=row.get("icon_url"),
                inspect_link=row.get("inspect_link"),
                tradable=row.get("tradable"),
                marketable=row.get("marketable"),
                item_type=row.get("item_type"),
                name_color=row.get("name_color"),
                tags=row.get("tags") or [],
            )
            for row in data.get("items") or []
        ]
        status = data.get("status")
        if status not in {"ok", "empty", "private", "rate_limited", "unavailable"}:
            return None
        return InventoryResult(
            status=status,
            items=items,
            fetched_at=data.get("fetched_at"),
            total_inventory_count=data.get("total_inventory_count"),
        )
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        log.warning("Ignoring invalid Redis inventory cache: %s", exc)
        return None


async def redis_cache_get(steamid: str, ttl: int) -> InventoryResult | None:
    if not settings.redis_url:
        return None
    redis = Redis.from_url(settings.redis_url, decode_responses=True)
    try:
        raw = await redis.get(_redis_key(steamid))
        if not raw:
            return None
        return _deserialize_result(raw)
    finally:
        await redis.aclose()


async def redis_cache_put(steamid: str, result: InventoryResult, ttl: int) -> None:
    if not settings.redis_url:
        return
    redis = Redis.from_url(settings.redis_url, decode_responses=True)
    try:
        await redis.set(_redis_key(steamid), _serialize_result(result), ex=ttl)
    except Exception as exc:
        log.warning("Failed to write Redis inventory cache for SteamID64=%s: %s", steamid, exc)
    finally:
        await redis.aclose()


async def fetch_cs2_inventory(client: httpx.AsyncClient, steamid: str) -> InventoryResult:
    if not re.fullmatch(r"[0-9]{17}", steamid or ""):
        log.error("Invalid SteamID64 format: %s", steamid)
        return InventoryResult("unavailable")
    blocked_until = _blocked_until.get(steamid, 0.0)
    if time.time() < blocked_until:
        log.warning("Steam inventory lookup blocked by recent 429 for SteamID64=%s", steamid)
        return InventoryResult("rate_limited")
    url = INVENTORY_URL.format(steamid=steamid)
    items = []
    cursor: str | None = None
    total_inventory_count: int | None = None
    for _ in range(MAX_PAGES):
        params = {"l": "english", "count": PAGE_COUNT}
        if cursor:
            params["start_assetid"] = cursor
        resp = None
        for attempt in range(3):
            try:
                resp = await client.get(url, params=params, timeout=20.0)
                break
            except (httpx.TimeoutException, httpx.ConnectError) as exc:
                log.warning("Steam inventory timeout attempt=%d steamid=%s error=%s", attempt + 1, steamid, exc)
                if attempt < 2:
                    await asyncio.sleep(1.0 * (2 ** attempt))
                else:
                    return InventoryResult("unavailable")
            except httpx.HTTPError as exc:
                log.warning("Steam inventory HTTP transport error steamid=%s error=%s", steamid, exc)
                return InventoryResult("unavailable")
        if resp is None:
            return InventoryResult("unavailable")
        log.info("Steam inventory response steamid=%s status=%d page_cursor=%s", steamid, resp.status_code, cursor)
        if resp.status_code == 429:
            retry_after = resp.headers.get("Retry-After")
            try:
                wait = max(300, int(retry_after or "300"))
            except ValueError:
                wait = 300
            _blocked_until[steamid] = time.time() + wait
            return InventoryResult("rate_limited")
        if resp.status_code == 403:
            return InventoryResult("private")
        if resp.status_code == 401:
            return InventoryResult("private")
        if resp.status_code >= 500:
            return InventoryResult("unavailable")
        if resp.status_code in (400, 404):
            # Steam uses these for empty or unknown inventories. Treat as empty only if we got nothing yet.
            status = "empty" if not items else "ok"
            return InventoryResult(status, items, fetched_at=time.time(), total_inventory_count=total_inventory_count)
        if resp.status_code != 200:
            return InventoryResult("unavailable")
        try:
            payload = resp.json()
        except ValueError:
            log.warning("Steam inventory returned invalid JSON steamid=%s", steamid)
            return InventoryResult("unavailable")
        if not isinstance(payload, dict):
            log.warning("Steam inventory returned non-object JSON steamid=%s type=%s", steamid, type(payload).__name__)
            return InventoryResult("unavailable")
        if payload.get("total_inventory_count") is not None:
            try:
                total_inventory_count = int(payload["total_inventory_count"])
            except (TypeError, ValueError):
                total_inventory_count = None
        log.debug("Steam inventory JSON steamid=%s assets=%d descriptions=%d more_items=%s more_start=%s",
                  steamid, len(payload.get("assets") or []) if isinstance(payload.get("assets"), list) else -1,
                  len(payload.get("descriptions") or []) if isinstance(payload.get("descriptions"), list) else -1,
                  payload.get("more_items"), payload.get("more_start"))
        if not payload.get("assets") and payload.get("success") in (False, 0):
            error = str(payload.get("error", "")).lower()
            status = "private" if "private" in error else "empty" if not items else "ok"
            return InventoryResult(status, items, fetched_at=time.time(), total_inventory_count=total_inventory_count)
        page_items, cursor, more = parse_inventory_page(payload, steamid)
        items.extend(page_items)
        if not more or not cursor:
            break
    status = "ok" if items else "empty"
    log.info("Steam inventory fetched steamid=%s status=%s item_count=%d total_inventory_count=%s",
             steamid, status, len(items), total_inventory_count)
    return InventoryResult(status, items, fetched_at=time.time(), total_inventory_count=total_inventory_count)
