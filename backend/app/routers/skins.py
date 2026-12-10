from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.catalog import service
from app.config import settings
from app.db import get_session
from app.schemas import CategoriesOut, SkinDetail, SkinPage
from app.services.prices import (
    build_market_hash_name,
    get_fx_rate,
    get_price_map,
    get_price_status,
    lookup_steam_price,
    lookup_price,
)

router = APIRouter(prefix="/api/skins", tags=["skins"])

SortParam = Literal["name_asc", "name_desc", "weapon_asc", "wear_asc", "rarity_asc"]


async def _attach_prices(page: SkinPage) -> SkinPage:
    price_map = await get_price_map()
    fx_rate = get_fx_rate()
    price_status = get_price_status()
    page.source.pricing_provider = price_status.provider if price_status.status in {"online", "partial", "cache"} else None
    page.source.pricing_synced_at = price_status.price_synced_at
    page.source.fx_provider = price_status.fx_provider if fx_rate is not None else None
    page.source.fx_synced_at = price_status.fx_synced_at
    for item in page.items:
        item.market_hash_name = build_market_hash_name(item.name, item.stattrak, item.souvenir)
    if price_map:
        page.source.prices_available = True
        for item in page.items:
            item.price_usd = lookup_price(price_map, item.name, item.stattrak, item.souvenir)
            if item.price_usd is not None:
                item.price_uzs = round(item.price_usd * fx_rate, 2) if fx_rate is not None else None
                item.price_provider = "skinport"
                item.price_synced_at = price_status.price_synced_at
    found_fallback = False
    for item in page.items:
        item.market_hash_name = build_market_hash_name(item.name, item.stattrak, item.souvenir)
        if item.price_usd is None:
            fallback_price = await lookup_steam_price(item.market_hash_name)
            if fallback_price is not None:
                found_fallback = True
                item.price_usd = fallback_price
                item.price_uzs = round(fallback_price * fx_rate, 2) if fx_rate is not None else None
                item.price_provider = "steam-community"
                item.price_synced_at = get_price_status().last_attempt_at
    if found_fallback:
        page.source.prices_available = True
    return page


@router.get("", response_model=SkinPage)
async def list_skins(
    page: int = Query(1, ge=1, le=10_000),
    page_size: int = Query(settings.default_page_size, ge=1, le=settings.max_page_size),
    sort: SortParam = "name_asc",
    category: str | None = Query(None, max_length=64),
    weapon: str | None = Query(None, max_length=128),
    wear: str | None = Query(None, max_length=64),
    rarity: str | None = Query(None, max_length=64),
    stattrak: bool | None = None,
    souvenir: bool | None = None,
    db: Session = Depends(get_session),
):
    return await _attach_prices(service.list_skins(
        db, allow_demo=settings.allow_demo_data, page=page, page_size=page_size, sort=sort,
        category=category, weapon=weapon, wear=wear, rarity=rarity, stattrak=stattrak, souvenir=souvenir,
    ))


@router.get("/search", response_model=SkinPage)
async def search_skins(
    q: str = Query(..., min_length=2, max_length=80),
    page: int = Query(1, ge=1, le=10_000),
    page_size: int = Query(settings.default_page_size, ge=1, le=settings.max_page_size),
    sort: SortParam = "name_asc",
    category: str | None = Query(None, max_length=64),
    wear: str | None = Query(None, max_length=64),
    rarity: str | None = Query(None, max_length=64),
    stattrak: bool | None = None,
    db: Session = Depends(get_session),
):
    return await _attach_prices(service.list_skins(
        db, allow_demo=settings.allow_demo_data, page=page, page_size=page_size, sort=sort,
        q=q, category=category, wear=wear, rarity=rarity, stattrak=stattrak,
    ))


@router.get("/categories", response_model=CategoriesOut)
def skin_categories(db: Session = Depends(get_session)):
    return service.categories(db, allow_demo=settings.allow_demo_data)


@router.get("/{skin_id}", response_model=SkinDetail)
async def skin_detail(skin_id: int, db: Session = Depends(get_session)):
    row, mode = service.get_skin(db, skin_id, allow_demo=settings.allow_demo_data)
    if row is None:
        raise HTTPException(status_code=404, detail="Skin topilmadi")
    skin_out = service.to_out(row)
    source = service.source_for(db, mode)
    price_map = await get_price_map()
    fx_rate = get_fx_rate()
    price_status = get_price_status()
    source.pricing_provider = price_status.provider if price_status.status in {"online", "partial", "cache"} else None
    source.pricing_synced_at = price_status.price_synced_at
    source.fx_provider = price_status.fx_provider if fx_rate is not None else None
    source.fx_synced_at = price_status.fx_synced_at
    skin_out.market_hash_name = build_market_hash_name(skin_out.name, skin_out.stattrak, skin_out.souvenir)
    if price_map:
        source.prices_available = True
        skin_out.price_usd = lookup_price(price_map, skin_out.name, skin_out.stattrak, skin_out.souvenir)
        if skin_out.price_usd is not None:
            skin_out.price_uzs = round(skin_out.price_usd * fx_rate, 2) if fx_rate is not None else None
            skin_out.price_provider = "skinport"
            skin_out.price_synced_at = price_status.price_synced_at
    if skin_out.price_usd is None:
        fallback_price = await lookup_steam_price(skin_out.market_hash_name or skin_out.name)
        if fallback_price is not None:
            source.prices_available = True
            skin_out.price_usd = fallback_price
            skin_out.price_uzs = round(fallback_price * fx_rate, 2) if fx_rate is not None else None
            skin_out.price_provider = "steam-community"
            skin_out.price_synced_at = get_price_status().last_attempt_at
    return SkinDetail(skin=skin_out, source=source)
