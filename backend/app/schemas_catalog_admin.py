from pydantic import BaseModel, Field


class CatalogAdminPatchIn(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    is_visible: bool | None = None
    is_featured: bool | None = None
    is_new: bool | None = None


class CatalogAdminCreateIn(BaseModel):
    source_id: str = Field(min_length=1, max_length=128)
    name: str = Field(min_length=1, max_length=255)
    weapon: str | None = Field(default=None, max_length=128)
    category: str | None = Field(default=None, max_length=64)
    wear: str | None = Field(default=None, max_length=64)
    rarity: str | None = Field(default=None, max_length=64)
    image: str | None = None
    stattrak: bool = False
    souvenir: bool = False
