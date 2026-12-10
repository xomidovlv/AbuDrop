"""Fetches a dataset through a provider, validates it, and upserts into PostgreSQL.

Invalid records are skipped and reported, never inserted.
"""
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.catalog.models import CatalogSkin
from app.catalog.normalize import normalize_many
from app.catalog.providers.base import CatalogProvider

log = logging.getLogger(__name__)


@dataclass
class SyncReport:
    dataset: str
    received: int = 0
    upserted: int = 0
    rejected: list[tuple[int, str]] = field(default_factory=list)
    new_names: list[str] = field(default_factory=list)


async def sync_skins(session: Session, provider: CatalogProvider, dataset: str = "skins_not_grouped") -> SyncReport:
    records = await provider.fetch_dataset(dataset)
    variants, rejected = normalize_many(records)
    report = SyncReport(dataset=dataset, received=len(records), rejected=rejected)
    if rejected:
        log.warning("%s: rejected %d of %d records (first: %s)", dataset, len(rejected), len(records), rejected[:3])

    existing = set(session.scalars(select(CatalogSkin.source_id).where(CatalogSkin.provider == provider.name)).all())
    report.new_names = [v.name for v in variants if v.source_id not in existing]

    now = datetime.now(timezone.utc)
    rows = [
        {
            "provider": provider.name,
            "source_id": v.source_id,
            "name": v.name,
            "weapon": v.weapon,
            "category": v.category,
            "pattern": v.pattern,
            "wear": v.wear,
            "stattrak": v.stattrak,
            "souvenir": v.souvenir,
            "rarity": v.rarity,
            "rarity_color": v.rarity_color,
            "paint_index": v.paint_index,
            "min_float": v.min_float,
            "max_float": v.max_float,
            "image": v.image,
            "description": v.description,
            "synced_at": now,
        }
        for v in variants
    ]
    # Batch in chunks to keep PostgreSQL parameter counts bounded.
    for start in range(0, len(rows), 1000):
        chunk = rows[start:start + 1000]
        stmt = insert(CatalogSkin).values(chunk)
        stmt = stmt.on_conflict_do_update(
            constraint="uq_catalog_provider_source",
            set_={c: stmt.excluded[c] for c in chunk[0] if c not in ("provider", "source_id")},
        )
        session.execute(stmt)
        report.upserted += len(chunk)
    session.commit()
    return report


def search_skins(session: Session, *, q: str | None = None, weapon: str | None = None,
                 category: str | None = None, wear: str | None = None,
                 stattrak: bool | None = None, limit: int = 24, offset: int = 0):
    stmt = select(CatalogSkin)
    if q:
        stmt = stmt.where(CatalogSkin.name.ilike(f"%{q.strip()}%"))
    if weapon:
        stmt = stmt.where(CatalogSkin.weapon == weapon)
    if category:
        stmt = stmt.where(CatalogSkin.category == category)
    if wear:
        stmt = stmt.where(CatalogSkin.wear == wear)
    if stattrak is not None:
        stmt = stmt.where(CatalogSkin.stattrak == stattrak)
    stmt = stmt.order_by(CatalogSkin.name, CatalogSkin.wear).limit(min(limit, 100)).offset(offset)
    return session.scalars(stmt).all()
