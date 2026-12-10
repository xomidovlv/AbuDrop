"""Admin Revenue & Commission settings + Seller Dashboard endpoints."""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_session
from app.deps import AdminContext, get_current_user, require_permission
from app.models import AdminAuditLog, User
from app.models_marketplace import CommissionRecord, CommissionSettings, Order

router = APIRouter(tags=["revenue"])


class CommissionSettingsIn(BaseModel):
    commission_rate: Decimal = Field(ge=Decimal("0.00"), le=Decimal("100.00"))
    enabled: bool = True
    min_commission: Decimal | None = Field(default=None, ge=Decimal("0.00"))
    max_commission: Decimal | None = Field(default=None, ge=Decimal("0.00"))


def _get_or_create_settings(db: Session) -> CommissionSettings:
    row = db.scalar(select(CommissionSettings).order_by(CommissionSettings.id.asc()))
    if row is None:
        row = CommissionSettings(commission_rate=Decimal("5.00"), enabled=True)
        db.add(row)
        db.commit()
        db.refresh(row)
    return row


@router.get("/api/admin/revenue/settings")
def get_commission_settings(
    ctx: AdminContext = Depends(require_permission("users:view")),
    db: Session = Depends(get_session),
):
    s = _get_or_create_settings(db)
    return {
        "commission_rate": str(s.commission_rate),
        "enabled": s.enabled,
        "min_commission": str(s.min_commission) if s.min_commission is not None else None,
        "max_commission": str(s.max_commission) if s.max_commission is not None else None,
        "updated_at": s.updated_at,
    }


@router.put("/api/admin/revenue/settings")
def update_commission_settings(
    body: CommissionSettingsIn,
    ctx: AdminContext = Depends(require_permission("admins:manage")),
    db: Session = Depends(get_session),
):
    if body.min_commission is not None and body.max_commission is not None and body.min_commission > body.max_commission:
        raise HTTPException(status_code=400, detail="min_commission max_commission dan katta bo'lishi mumkin emas")
    s = _get_or_create_settings(db)
    s.commission_rate = body.commission_rate
    s.enabled = body.enabled
    s.min_commission = body.min_commission
    s.max_commission = body.max_commission
    s.updated_by_user_id = ctx.user.id
    db.add(
        AdminAuditLog(
            actor_user_id=ctx.user.id,
            action="commission_settings_updated",
            details=json.dumps({
                "commission_rate": str(body.commission_rate),
                "enabled": body.enabled,
                "min_commission": str(body.min_commission) if body.min_commission is not None else None,
                "max_commission": str(body.max_commission) if body.max_commission is not None else None,
            }),
        )
    )
    db.commit()
    db.refresh(s)
    return {
        "commission_rate": str(s.commission_rate),
        "enabled": s.enabled,
        "min_commission": str(s.min_commission) if s.min_commission is not None else None,
        "max_commission": str(s.max_commission) if s.max_commission is not None else None,
        "updated_at": s.updated_at,
    }


@router.get("/api/admin/revenue/overview")
def get_revenue_overview(
    ctx: AdminContext = Depends(require_permission("users:view")),
    db: Session = Depends(get_session),
):
    now = datetime.now(timezone.utc)
    day_ago = now - timedelta(days=1)
    week_ago = now - timedelta(days=7)
    month_ago = now - timedelta(days=30)

    total_rev = db.scalar(select(func.coalesce(func.sum(CommissionRecord.commission_amount), 0))) or Decimal("0.00")
    daily_rev = db.scalar(
        select(func.coalesce(func.sum(CommissionRecord.commission_amount), 0)).where(CommissionRecord.created_at >= day_ago)
    ) or Decimal("0.00")
    weekly_rev = db.scalar(
        select(func.coalesce(func.sum(CommissionRecord.commission_amount), 0)).where(CommissionRecord.created_at >= week_ago)
    ) or Decimal("0.00")
    monthly_rev = db.scalar(
        select(func.coalesce(func.sum(CommissionRecord.commission_amount), 0)).where(CommissionRecord.created_at >= month_ago)
    ) or Decimal("0.00")
    total_volume = db.scalar(select(func.coalesce(func.sum(CommissionRecord.gross_amount), 0))) or Decimal("0.00")

    completed = db.scalar(select(func.count()).select_from(Order).where(Order.status == "completed")) or 0
    pending = db.scalar(select(func.count()).select_from(Order).where(Order.status == "pending")) or 0
    cancelled = db.scalar(select(func.count()).select_from(Order).where(Order.status == "cancelled")) or 0
    refunded = db.scalar(select(func.count()).select_from(Order).where(Order.status == "refunded")) or 0

    return {
        "currency": "USD",
        "total_revenue": str(Decimal(total_rev).quantize(Decimal("0.01"))),
        "daily_revenue": str(Decimal(daily_rev).quantize(Decimal("0.01"))),
        "weekly_revenue": str(Decimal(weekly_rev).quantize(Decimal("0.01"))),
        "monthly_revenue": str(Decimal(monthly_rev).quantize(Decimal("0.01"))),
        "total_volume": str(Decimal(total_volume).quantize(Decimal("0.01"))),
        "orders": {
            "completed": completed,
            "pending": pending,
            "cancelled": cancelled,
            "refunded": refunded,
        },
        "trading_enabled": False,
    }


@router.get("/api/seller/dashboard")
def seller_dashboard(user: User = Depends(get_current_user), db: Session = Depends(get_session)):
    completed = db.scalar(select(func.count()).select_from(Order).where(Order.seller_user_id == user.id, Order.status == "completed")) or 0
    pending = db.scalar(select(func.count()).select_from(Order).where(Order.seller_user_id == user.id, Order.status == "pending")) or 0
    rows = db.execute(
        select(CommissionRecord, Order)
        .join(Order, CommissionRecord.order_id == Order.id)
        .where(Order.seller_user_id == user.id)
        .order_by(CommissionRecord.created_at.desc())
        .limit(50)
    ).all()
    gross_total = sum((r.CommissionRecord.gross_amount for r in rows), Decimal("0.00"))
    fee_total = sum((r.CommissionRecord.commission_amount for r in rows), Decimal("0.00"))
    net_total = sum((r.CommissionRecord.seller_net_amount for r in rows), Decimal("0.00"))
    return {
        "currency": "USD",
        "trading_enabled": False,
        "completed_orders": completed,
        "pending_orders": pending,
        "gross_sales": str(gross_total.quantize(Decimal("0.01"))),
        "platform_fees": str(fee_total.quantize(Decimal("0.01"))),
        "net_earnings": str(net_total.quantize(Decimal("0.01"))),
        "transactions": [
            {
                "order_id": r.Order.id,
                "gross_amount": str(r.CommissionRecord.gross_amount),
                "commission_rate": str(r.CommissionRecord.commission_rate),
                "commission_amount": str(r.CommissionRecord.commission_amount),
                "seller_net_amount": str(r.CommissionRecord.seller_net_amount),
                "currency": r.CommissionRecord.currency,
                "status": r.Order.status,
                "created_at": r.CommissionRecord.created_at,
            }
            for r in rows
        ],
    }
