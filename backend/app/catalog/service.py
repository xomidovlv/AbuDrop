"""Query layer for catalog endpoints. Catalog rows never contain marketplace prices."""
from datetime import datetime
from typing import Literal

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.catalog.models import CatalogSkin
from app.schemas import CategoriesOut, FacetValue, SkinOut, SkinPage, SourceInfo

SortKey = Literal["name_asc", "name_desc", "weapon_asc", "wear_asc", "rarity_asc"]

SORTS = {
    "name_asc": [CatalogSkin.name.asc(), CatalogSkin.wear.asc()],
    "name_desc": [CatalogSkin.name.desc(), CatalogSkin.wear.asc()],
    "weapon_asc": [CatalogSkin.weapon.asc(), CatalogSkin.name.asc()],
    "wear_asc": [CatalogSkin.wear.asc(), CatalogSkin.name.asc()],
    "rarity_asc": [CatalogSkin.rarity.asc(), CatalogSkin.name.asc()],
}

WEAR_ORDER = ["Factory New", "Minimal Wear", "Field-Tested", "Well-Worn", "Battle-Scarred"]


def build_filters(
    q: str | None,
    category: str | None,
    weapon: str | None,
    wear: str | None,
    rarity: str | None,
    stattrak: bool | None,
    souvenir: bool | None,
    mode: str,
):
    conds = []
    conds.append(CatalogSkin.is_visible.is_(True))
    if mode == "live":
        conds.append(CatalogSkin.provider != "demo")
    else:
        conds.append(CatalogSkin.provider == "demo")
    if q:
        term = f"%{q.strip().lower()}%"
        conds.append(or_(func.lower(CatalogSkin.name).like(term), func.lower(CatalogSkin.weapon).like(term)))
    if category:
        conds.append(CatalogSkin.category == category)
    if weapon:
        conds.append(CatalogSkin.weapon == weapon)
    if wear:
        conds.append(CatalogSkin.wear == wear)
    if rarity:
        conds.append(CatalogSkin.rarity == rarity)
    if stattrak is not None:
        conds.append(CatalogSkin.stattrak == stattrak)
    if souvenir is not None:
        conds.append(CatalogSkin.souvenir == souvenir)
    return conds


def active_mode(session: Session, allow_demo: bool) -> str:
    """Use live rows when any exist; fall back to demo rows only when allowed."""
    has_live = session.scalar(select(func.count()).select_from(CatalogSkin).where(CatalogSkin.provider != "demo"))
    if has_live:
        return "live"
    return "demo" if allow_demo else "live"


def source_for(session: Session, mode: str) -> SourceInfo:
    if mode == "demo":
        return SourceInfo(provider="demo", mode="demo", synced_at=None, prices_available=False)
    synced = session.scalar(select(func.max(CatalogSkin.synced_at)).where(CatalogSkin.provider != "demo"))
    provider = session.scalar(select(CatalogSkin.provider).where(CatalogSkin.provider != "demo").limit(1)) or "bymykel"
    return SourceInfo(provider=provider, mode="live", synced_at=synced, prices_available=False)


def to_out(row: CatalogSkin) -> SkinOut:
    out = SkinOut.model_validate(row)
    out.is_demo = row.provider == "demo"
    return out


def list_skins(
    session: Session,
    *,
    allow_demo: bool,
    page: int,
    page_size: int,
    sort: SortKey,
    q: str | None = None,
    category: str | None = None,
    weapon: str | None = None,
    wear: str | None = None,
    rarity: str | None = None,
    stattrak: bool | None = None,
    souvenir: bool | None = None,
) -> SkinPage:
    mode = active_mode(session, allow_demo)
    conds = build_filters(q, category, weapon, wear, rarity, stattrak, souvenir, mode)
    total = session.scalar(select(func.count()).select_from(CatalogSkin).where(*conds)) or 0
    rows = session.scalars(
        select(CatalogSkin).where(*conds).order_by(*SORTS[sort]).offset((page - 1) * page_size).limit(page_size)
    ).all()
    pages = max(1, -(-total // page_size))
    return SkinPage(
        items=[to_out(r) for r in rows],
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
        source=source_for(session, mode),
    )


def get_skin(session: Session, skin_id: int, allow_demo: bool):
    mode = active_mode(session, allow_demo)
    row = session.get(CatalogSkin, skin_id)
    if row is None or (mode == "live" and row.provider == "demo") or (mode == "demo" and row.provider != "demo"):
        return None, mode
    return row, mode


def categories(session: Session, allow_demo: bool) -> CategoriesOut:
    mode = active_mode(session, allow_demo)
    conds = build_filters(None, None, None, None, None, None, None, mode)

    def facet(col, order_wear=False) -> list[FacetValue]:
        rows = session.execute(
            select(col, func.count()).where(*conds, col.is_not(None)).group_by(col)
        ).all()
        items = [FacetValue(value=v, count=c) for v, c in rows]
        if order_wear:
            items.sort(key=lambda f: WEAR_ORDER.index(f.value) if f.value in WEAR_ORDER else 99)
        else:
            items.sort(key=lambda f: f.value.lower())
        return items

    return CategoriesOut(
        categories=facet(CatalogSkin.category),
        weapons=facet(CatalogSkin.weapon),
        wears=facet(CatalogSkin.wear, order_wear=True),
        rarities=facet(CatalogSkin.rarity),
        source=source_for(session, mode),
    )
