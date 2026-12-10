from datetime import datetime

from pydantic import BaseModel, Field


class AdminMeOut(BaseModel):
    user_id: int
    telegram_id: int
    role: str
    role_label: str
    permissions: list[str]


class AuditOut(BaseModel):
    id: int
    action: str
    actor_user_id: int | None
    target_user_id: int | None
    reason: str | None
    details: str | None
    created_at: datetime


class AuditPage(BaseModel):
    items: list[AuditOut]
    total: int


class AdminUserOut(BaseModel):
    id: int
    telegram_id: int
    username: str | None
    first_name: str | None
    last_name: str | None
    is_blocked: bool
    blocked_reason: str | None
    blocked_at: datetime | None
    blocked_by_user_id: int | None
    last_login_at: datetime | None
    created_at: datetime
    phone_verified: bool = False
    registered_at: datetime | None = None
    phone_number: str | None = None


class UserPage(BaseModel):
    items: list[AdminUserOut]
    total: int
    page: int
    pages: int


class BlockIn(BaseModel):
    reason: str = Field(min_length=1, max_length=400)


class AdminOut(BaseModel):
    id: int
    user_id: int
    telegram_id: int
    username: str | None
    first_name: str | None
    role: str
    role_label: str
    is_active: bool
    created_at: datetime


class AdminAddIn(BaseModel):
    telegram_id: int = Field(gt=0, lt=10**12)
    role: str = Field(pattern="^(super_admin|admin|moderator|support|accountant)$")


class AdminPatchIn(BaseModel):
    role: str | None = Field(default=None, pattern="^(super_admin|admin|moderator|support|accountant)$")
    is_active: bool | None = None


class BroadcastButtonIn(BaseModel):
    text: str = Field(min_length=1, max_length=64)
    url: str = Field(min_length=8, max_length=512)


class BroadcastDraftIn(BaseModel):
    text: str = Field(min_length=1, max_length=4096)
    image_url: str | None = Field(default=None, max_length=512)
    buttons: list[BroadcastButtonIn] = Field(default_factory=list, max_length=5)


class BroadcastConfirmIn(BaseModel):
    confirm: bool


class BroadcastOut(BaseModel):
    id: int
    text: str
    image_url: str | None
    buttons: list[BroadcastButtonIn]
    status: str
    total_recipients: int
    sent_count: int
    failed_count: int
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
