"""Response schemas. Every catalog item states where its data came from."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

DataMode = Literal["live", "demo"]


class SourceInfo(BaseModel):
    provider: str = Field(description="Data provider, e.g. 'bymykel' or 'demo'")
    mode: DataMode = Field(description="'live' = provider data; 'demo' = clearly labelled sample rows")
    synced_at: datetime | None = None
    prices_available: bool = False
    pricing_provider: str | None = None
    pricing_synced_at: datetime | None = None
    fx_provider: str | None = None
    fx_synced_at: datetime | None = None


class SkinOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    provider: str
    source_id: str
    name: str
    weapon: str | None = None
    category: str | None = None
    pattern: str | None = None
    wear: str | None = None
    stattrak: bool = False
    souvenir: bool = False
    rarity: str | None = None
    rarity_color: str | None = None
    paint_index: str | None = None
    min_float: float | None = None
    max_float: float | None = None
    image: str | None = None
    description: str | None = None
    is_demo: bool = False
    is_visible: bool = True
    is_featured: bool = False
    is_new: bool = False
    price_usd: float | None = None
    price_uzs: float | None = None
    market_hash_name: str | None = None
    price_provider: str | None = None
    price_synced_at: datetime | None = None


class SkinPage(BaseModel):
    items: list[SkinOut]
    total: int
    page: int
    page_size: int
    pages: int
    source: SourceInfo


class SkinDetail(BaseModel):
    skin: SkinOut
    source: SourceInfo


class FacetValue(BaseModel):
    value: str
    count: int


class CategoriesOut(BaseModel):
    categories: list[FacetValue]
    weapons: list[FacetValue]
    wears: list[FacetValue]
    rarities: list[FacetValue]
    source: SourceInfo
