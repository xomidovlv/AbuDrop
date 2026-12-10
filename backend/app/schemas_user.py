from pydantic import BaseModel, ConfigDict, Field

from app.models import User


class TelegramLoginIn(BaseModel):
    init_data: str = Field(min_length=1, max_length=4096)


class DevLoginIn(BaseModel):
    telegram_id: int = Field(gt=0, lt=10**12)
    username: str | None = Field(default=None, max_length=64)


class AuthConfigOut(BaseModel):
    telegram_auth: bool
    dev_mock_auth: bool


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    telegram_id: int
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    is_dev_account: bool = False

    @classmethod
    def from_model(cls, u: User) -> "UserOut":
        return cls.model_validate(u)


class AuthOut(BaseModel):
    token: str
    user: UserOut


class SteamStatusOut(BaseModel):
    linked: bool
    steam_id64: str | None = None
    username: str | None = None
    avatar: str | None = None
    profile_url: str | None = None
    linked_at: str | None = None
    has_trade_url: bool = False
    profile_source: str | None = Field(default=None, description="'steam_web_api' or 'stored' or null")


class MeOut(BaseModel):
    user: UserOut
    steam: SteamStatusOut
    new_skins_notifications: bool


class TradeUrlIn(BaseModel):
    trade_url: str = Field(min_length=1, max_length=300)


class TradeUrlOut(BaseModel):
    has_trade_url: bool
    masked: str | None = None
    url: str | None = Field(default=None, description="Only returned when reveal=true, to the owner")


class InventoryItemOut(BaseModel):
    asset_id: str
    class_id: str | None = None
    instance_id: str | None = None
    amount: int = 1
    name: str | None = None
    market_hash_name: str | None = None
    weapon: str | None = None
    exterior: str | None = None
    float_value: float | None = Field(default=None, description="Not available from the public inventory endpoint")
    icon_url: str | None = None
    inspect_link: str | None = None
    tradable: bool | None = None
    marketable: bool | None = None
    rarity: str | None = None
    rarity_color: str | None = None
    item_type: str | None = None
    name_color: str | None = None
    tags: list[str] = []


class InventoryOut(BaseModel):
    status: str
    message: str
    items: list[InventoryItemOut]
    item_count: int
    cached: bool
    fetched_at: float | None = None
    total_inventory_count: int | None = None


class FavoriteOut(BaseModel):
    skin_id: int
    name: str
    weapon: str | None = None
    wear: str | None = None
    rarity: str | None = None
    image: str | None = None
    is_demo: bool = False


class FavoriteListOut(BaseModel):
    items: list[FavoriteOut]
    total: int


class NotificationPrefsIn(BaseModel):
    new_skins: bool


class NotificationPrefsOut(BaseModel):
    new_skins: bool
    price_changes_available: bool = False
