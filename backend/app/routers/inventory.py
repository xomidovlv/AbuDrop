import time
import re
from datetime import datetime, timezone

import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_session
from app.deps import get_current_user
from app.models import User
from app.schemas_user import InventoryItemOut, InventoryOut
from app.services.inventory import (
    InventoryResult,
    cache_get,
    cache_put,
    fetch_cs2_inventory,
    redis_cache_get,
    redis_cache_put,
)

router = APIRouter(prefix="/api/steam/inventory", tags=["steam", "inventory"])

# Per-process cooldown for manual refresh (replace with Redis when running several workers).
_last_refresh: dict[int, float] = {}


def _to_out(result: InventoryResult, cached: bool) -> InventoryOut:
    items = [
        InventoryItemOut(
            asset_id=i.asset_id, class_id=i.class_id, instance_id=i.instance_id, amount=i.amount,
            name=i.name, market_hash_name=i.market_hash_name,
            weapon=i.weapon, exterior=i.exterior, float_value=None, icon_url=i.icon_url,
            inspect_link=i.inspect_link, tradable=i.tradable, marketable=i.marketable,
            rarity=i.rarity, rarity_color=i.rarity_color,
            item_type=i.item_type, name_color=i.name_color, tags=i.tags,
        )
        for i in result.items
    ]
    return InventoryOut(status=result.status, message=result.message, items=items, item_count=len(items),
                        cached=cached, fetched_at=result.fetched_at,
                        total_inventory_count=result.total_inventory_count)


def _require_link(user: User) -> str:
    if not user.steam_id64:
        raise HTTPException(status_code=409, detail="Avval Steam hisobingizni ulang")
    steamid = user.steam_id64
    if not re.fullmatch(r"[0-9]{17}", steamid):
        raise HTTPException(status_code=422, detail="SteamID64 noto'g'ri. Faqat 17 raqamli SteamID64 talab qilinadi.")
    if not (steamid.startswith("7656119") and int(steamid) > 76561197960265728):
        raise HTTPException(status_code=422, detail="SteamID64 Steam hisobining to'g'ri ID raqami emas.")
    return steamid


async def _load(user: User, db: Session, force: bool) -> InventoryOut:
    steamid = _require_link(user)
    if not force:
        hit = cache_get(steamid, settings.inventory_cache_ttl)
        if hit is not None:
            return _to_out(hit, cached=True)
        redis_hit = await redis_cache_get(steamid, settings.inventory_cache_ttl)
        if redis_hit is not None:
            cache_put(steamid, redis_hit)
            return _to_out(redis_hit, cached=True)
    async with httpx.AsyncClient(headers={"User-Agent": "ABUDROP/0.1"}) as client:
        result = await fetch_cs2_inventory(client, steamid)
    if result.status in ("ok", "empty", "private"):
        cache_put(steamid, result)
        await redis_cache_put(steamid, result, settings.inventory_cache_ttl)
    if result.status == "ok":
        user.inventory_last_synced_at = datetime.now(timezone.utc)
        db.commit()
    return _to_out(result, cached=False)


@router.get("", response_model=InventoryOut)
async def get_inventory(user: User = Depends(get_current_user), db: Session = Depends(get_session)):
    return await _load(user, db, force=False)


@router.post("/refresh", response_model=InventoryOut)
async def refresh_inventory(user: User = Depends(get_current_user), db: Session = Depends(get_session)):
    _require_link(user)
    last = _last_refresh.get(user.id, 0.0)
    wait = settings.inventory_refresh_cooldown - (time.time() - last)
    if wait > 0:
        raise HTTPException(status_code=429, detail=f"{int(wait) + 1} soniyadan keyin qayta urinib ko'ring")
    _last_refresh[user.id] = time.time()
    return await _load(user, db, force=True)
