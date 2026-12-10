from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, Index, String, Text, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class CatalogSkin(Base):
    """One row per skin variant (wear + stattrak/souvenir), keyed by provider id."""
    __tablename__ = "catalog_skins"
    __table_args__ = (
        Index("ix_catalog_skins_weapon", "weapon"),
        Index("ix_catalog_skins_category", "category"),
        Index("ix_catalog_skins_wear", "wear"),
        Index("ix_catalog_skins_name", "name"),
        UniqueConstraint("provider", "source_id", name="uq_catalog_provider_source"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    provider: Mapped[str] = mapped_column(String(32), index=True)
    source_id: Mapped[str] = mapped_column(String(128))
    name: Mapped[str] = mapped_column(String(255))
    weapon: Mapped[str | None] = mapped_column(String(128))
    category: Mapped[str | None] = mapped_column(String(64))
    pattern: Mapped[str | None] = mapped_column(String(128))
    wear: Mapped[str | None] = mapped_column(String(64))
    stattrak: Mapped[bool] = mapped_column(Boolean, default=False)
    souvenir: Mapped[bool] = mapped_column(Boolean, default=False)
    rarity: Mapped[str | None] = mapped_column(String(64))
    rarity_color: Mapped[str | None] = mapped_column(String(16))
    paint_index: Mapped[str | None] = mapped_column(String(16))
    min_float: Mapped[float | None] = mapped_column(Float)
    max_float: Mapped[float | None] = mapped_column(Float)
    image: Mapped[str | None] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)
    is_visible: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_new: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    synced_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
