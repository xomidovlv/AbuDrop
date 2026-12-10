from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class AdminOrderStatusIn(BaseModel):
    status: str = Field(min_length=3, max_length=24)
    admin_note: str | None = Field(default=None, max_length=2000)
    refund_reason: str | None = Field(default=None, max_length=2000)
    trade_confirmed: bool = False


class AdminOrderOut(BaseModel):
    id: int
    listing_id: int
    buyer_user_id: int
    buyer_telegram_id: int | None
    seller_user_id: int
    seller_telegram_id: int | None
    skin_id: int
    skin_name: str | None
    gross_amount: Decimal
    currency: str
    status: str
    admin_note: str | None
    refund_reason: str | None
    trade_confirmed_at: datetime | None
    idempotency_key: str
    created_at: datetime
    updated_at: datetime
