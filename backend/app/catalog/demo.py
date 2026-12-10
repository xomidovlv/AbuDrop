"""DEMO rows only. Names are prefixed 'DEMO' and provider is 'demo' so they can never
be mistaken for ByMykel data. Contains no prices, no images and no market claims."""
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.catalog.models import CatalogSkin

DEMO_ROWS = [
    ("demo-1", "DEMO Desert Eagle | Sample Pattern", "Desert Eagle", "Pistols", "Factory New", "Mil-Spec Grade", "#4b69ff", False),
    ("demo-2", "DEMO Desert Eagle | Sample Pattern", "Desert Eagle", "Pistols", "Field-Tested", "Mil-Spec Grade", "#4b69ff", True),
    ("demo-3", "DEMO AK-47 | Sample Pattern", "AK-47", "Rifles", "Minimal Wear", "Restricted", "#8847ff", False),
    ("demo-4", "DEMO AWP | Sample Pattern", "AWP", "Sniper Rifles", "Well-Worn", "Classified", "#d32ce6", False),
    ("demo-5", "DEMO Karambit | Sample Pattern", "Karambit", "Knives", "Battle-Scarred", "Covert", "#eb4b4b", False),
]


def seed_demo(session: Session) -> int:
    rows = [
        {
            "provider": "demo", "source_id": sid, "name": name, "weapon": weapon, "category": cat,
            "pattern": "Sample", "wear": wear, "stattrak": st, "souvenir": False, "rarity": rarity,
            "rarity_color": color, "paint_index": None, "min_float": None, "max_float": None,
            "image": None, "description": "DEMO data - not real catalog information.",
        }
        for sid, name, weapon, cat, wear, rarity, color, st in DEMO_ROWS
    ]
    stmt = insert(CatalogSkin).values(rows)
    stmt = stmt.on_conflict_do_nothing(constraint="uq_catalog_provider_source")
    session.execute(stmt)
    session.commit()
    return len(rows)
