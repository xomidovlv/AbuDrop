import math
from decimal import Decimal
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_session
from app.deps import AdminContext, require_permission
from app.models import AdminAuditLog, User
from app.models_marketplace import (
    ErrorEvent,
    Promotion,
    ReferralCode,
    ReferralUse,
    SellerBalance,
    SupportMessage,
    SupportTicket,
    WalletLedger,
)

router = APIRouter(prefix="/api/admin", tags=["admin", "operations"])


class WalletAdjustmentIn(BaseModel):
    user_id: int = Field(gt=0)
    amount: Decimal = Field(max_digits=14, decimal_places=2)
    currency: str = Field(default="USD", pattern="^[A-Z]{3}$")
    idempotency_key: str = Field(min_length=8, max_length=64)
    note: str = Field(min_length=3, max_length=2000)
    order_id: int | None = None


class PromotionIn(BaseModel):
    code: str = Field(min_length=3, max_length=64)
    kind: str = Field(pattern="^(percent|fixed)$")
    value: Decimal = Field(gt=Decimal("0"), max_digits=12, decimal_places=2)
    minimum_amount: Decimal | None = Field(default=None, gt=Decimal("0"), max_digits=12, decimal_places=2)
    usage_limit: int | None = Field(default=None, gt=0)
    is_active: bool = True


class SupportReplyIn(BaseModel):
    message: str = Field(min_length=1, max_length=5000)
    is_internal: bool = False


class SupportStatusIn(BaseModel):
    status: str = Field(pattern="^(open|in_progress|resolved|closed)$")
    assigned_admin_id: int | None = None


@router.get("/finance/balances")
def finance_balances(
    ctx: AdminContext = Depends(require_permission("finance:view")),
    db: Session = Depends(get_session),
):
    rows = db.scalars(select(SellerBalance).order_by(SellerBalance.updated_at.desc())).all()
    return {
        "items": [
            {
                "user_id": row.user_id,
                "currency": row.currency,
                "available_amount": str(row.available_amount),
                "pending_amount": str(row.pending_amount),
                "updated_at": row.updated_at,
            }
            for row in rows
        ],
        "total_available": str(sum((row.available_amount for row in rows), Decimal("0.00")).quantize(Decimal("0.01"))),
        "total_pending": str(sum((row.pending_amount for row in rows), Decimal("0.00")).quantize(Decimal("0.01"))),
    }


@router.post("/finance/adjust")
def finance_adjust(
    body: WalletAdjustmentIn,
    ctx: AdminContext = Depends(require_permission("finance:manage")),
    db: Session = Depends(get_session),
):
    if body.amount == Decimal("0"):
        raise HTTPException(status_code=422, detail="Adjustments miqdori nol bo'lishi mumkin emas")
    existing = db.scalar(select(WalletLedger).where(WalletLedger.idempotency_key == body.idempotency_key))
    if existing:
        return {
            "id": existing.id,
            "idempotent": True,
            "user_id": existing.user_id,
            "amount": str(existing.amount),
            "balance_after": str(existing.balance_after),
        }
    user = db.get(User, body.user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")
    balance = db.scalar(select(SellerBalance).where(SellerBalance.user_id == body.user_id, SellerBalance.currency == body.currency))
    if balance is None:
        balance = SellerBalance(user_id=body.user_id, currency=body.currency, available_amount=Decimal("0.00"), pending_amount=Decimal("0.00"))
        db.add(balance)
        db.flush()
    balance_after = balance.available_amount + body.amount
    if balance_after < Decimal("0"):
        raise HTTPException(status_code=422, detail="Adjustments mavjud balansdan oshib ketadi")
    balance.available_amount = balance_after
    entry = WalletLedger(
        user_id=body.user_id,
        entry_type="admin_adjustment",
        amount=body.amount,
        currency=body.currency,
        balance_after=balance_after,
        idempotency_key=body.idempotency_key,
        order_id=body.order_id,
        initiator_user_id=ctx.user.id,
        note=body.note.strip(),
    )
    db.add(entry)
    db.add(AdminAuditLog(actor_user_id=ctx.user.id, action="wallet.adjustment", target_user_id=body.user_id, details=f'{{"amount":"{body.amount}","currency":"{body.currency}","idempotency_key":"{body.idempotency_key}"}}'))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.scalar(select(WalletLedger).where(WalletLedger.idempotency_key == body.idempotency_key))
        if existing is None:
            raise
        return {"id": existing.id, "idempotent": True, "user_id": existing.user_id, "amount": str(existing.amount), "balance_after": str(existing.balance_after)}
    db.refresh(entry)
    return {"id": entry.id, "idempotent": False, "user_id": entry.user_id, "amount": str(entry.amount), "balance_after": str(entry.balance_after)}


@router.get("/finance/ledger")
def finance_ledger(
    user_id: int | None = Query(default=None),
    page: int = Query(default=1, ge=1, le=100_000),
    page_size: int = Query(default=50, ge=1, le=100),
    ctx: AdminContext = Depends(require_permission("finance:view")),
    db: Session = Depends(get_session),
):
    conds = [WalletLedger.user_id == user_id] if user_id else []
    total = db.scalar(select(func.count()).select_from(WalletLedger).where(*conds)) or 0
    rows = db.scalars(select(WalletLedger).where(*conds).order_by(WalletLedger.created_at.desc(), WalletLedger.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return {
        "items": [
            {
                "id": row.id,
                "user_id": row.user_id,
                "entry_type": row.entry_type,
                "amount": str(row.amount),
                "currency": row.currency,
                "balance_after": str(row.balance_after),
                "idempotency_key": row.idempotency_key,
                "order_id": row.order_id,
                "initiator_user_id": row.initiator_user_id,
                "note": row.note,
                "created_at": row.created_at,
            }
            for row in rows
        ],
        "total": total,
        "page": page,
        "pages": max(1, math.ceil(total / page_size)),
    }


@router.get("/promotions")
def list_promotions(ctx: AdminContext = Depends(require_permission("settings:view")), db: Session = Depends(get_session)):
    rows = db.scalars(select(Promotion).order_by(Promotion.created_at.desc())).all()
    return [
        {"id": row.id, "code": row.code, "kind": row.kind, "value": str(row.value), "minimum_amount": str(row.minimum_amount) if row.minimum_amount is not None else None,
         "usage_limit": row.usage_limit, "used_count": row.used_count, "starts_at": row.starts_at, "ends_at": row.ends_at, "is_active": row.is_active}
        for row in rows
    ]


@router.post("/promotions", status_code=201)
def create_promotion(body: PromotionIn, ctx: AdminContext = Depends(require_permission("settings:manage")), db: Session = Depends(get_session)):
    if body.kind == "percent" and body.value > Decimal("100"):
        raise HTTPException(status_code=422, detail="Foiz chegirma 100% dan oshmasligi kerak")
    if db.scalar(select(Promotion).where(Promotion.code == body.code.upper())):
        raise HTTPException(status_code=409, detail="Bu promo kod mavjud")
    row = Promotion(code=body.code.upper(), kind=body.kind, value=body.value, minimum_amount=body.minimum_amount,
                    usage_limit=body.usage_limit, used_count=0, is_active=body.is_active, created_by_user_id=ctx.user.id)
    db.add(row)
    db.add(AdminAuditLog(actor_user_id=ctx.user.id, action="promotion.created", details=f'{{"code":"{row.code}"}}'))
    db.commit()
    db.refresh(row)
    return {"id": row.id, "code": row.code, "kind": row.kind, "value": str(row.value), "is_active": row.is_active}


@router.get("/referrals")
def list_referrals(ctx: AdminContext = Depends(require_permission("settings:view")), db: Session = Depends(get_session)):
    codes = db.scalars(select(ReferralCode).order_by(ReferralCode.created_at.desc())).all()
    items = []
    for code in codes:
        uses = db.scalar(select(func.count()).select_from(ReferralUse).where(ReferralUse.referral_code_id == code.id)) or 0
        granted = db.scalar(select(func.count()).select_from(ReferralUse).where(ReferralUse.referral_code_id == code.id, ReferralUse.reward_granted.is_(True))) or 0
        items.append({"code": code.code, "user_id": code.user_id, "reward_amount": str(code.reward_amount), "is_active": code.is_active, "uses": uses, "rewarded": granted})
    return {"items": items}


@router.get("/support/tickets")
def list_support(
    status: str | None = Query(default=None, pattern="^(open|in_progress|resolved|closed)$"),
    ctx: AdminContext = Depends(require_permission("orders:manage")),
    db: Session = Depends(get_session),
):
    query = select(SupportTicket).order_by(SupportTicket.updated_at.desc())
    if status:
        query = query.where(SupportTicket.status == status)
    rows = db.scalars(query.limit(100)).all()
    return {
        "items": [
            {"id": row.id, "user_id": row.user_id, "category": row.category, "subject": row.subject,
             "priority": row.priority, "status": row.status, "assigned_admin_id": row.assigned_admin_id,
             "created_at": row.created_at, "updated_at": row.updated_at}
            for row in rows
        ]
    }


@router.patch("/support/tickets/{ticket_id}")
def patch_support(
    ticket_id: int,
    body: SupportStatusIn,
    ctx: AdminContext = Depends(require_permission("orders:manage")),
    db: Session = Depends(get_session),
):
    row = db.get(SupportTicket, ticket_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Ticket topilmadi")
    row.status = body.status
    row.assigned_admin_id = body.assigned_admin_id
    row.updated_at = datetime.now(timezone.utc)
    db.add(AdminAuditLog(actor_user_id=ctx.user.id, action="support.ticket_updated", target_user_id=row.user_id,
                         details=f'{{"ticket_id":{ticket_id},"status":"{body.status}"}}'))
    db.commit()
    db.refresh(row)
    return {"id": row.id, "status": row.status, "assigned_admin_id": row.assigned_admin_id}


@router.post("/support/tickets/{ticket_id}/reply")
def reply_support(
    ticket_id: int,
    body: SupportReplyIn,
    ctx: AdminContext = Depends(require_permission("orders:manage")),
    db: Session = Depends(get_session),
):
    ticket = db.get(SupportTicket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket topilmadi")
    message = SupportMessage(ticket_id=ticket_id, author_user_id=ctx.user.id, message=body.message.strip(), is_internal=body.is_internal)
    ticket.updated_at = datetime.now(timezone.utc)
    db.add(message)
    db.commit()
    db.refresh(message)
    return {"id": message.id, "ticket_id": ticket_id, "is_internal": message.is_internal, "created_at": message.created_at}


@router.get("/errors")
def list_errors(
    unresolved_only: bool = False,
    ctx: AdminContext = Depends(require_permission("security:view")),
    db: Session = Depends(get_session),
):
    query = select(ErrorEvent).order_by(ErrorEvent.created_at.desc())
    if unresolved_only:
        query = query.where(ErrorEvent.resolved.is_(False))
    rows = db.scalars(query.limit(200)).all()
    return {
        "items": [
            {"id": row.id, "service": row.service, "error_type": row.error_type, "message": row.message,
             "request_id": row.request_id, "http_status": row.http_status, "frequency": row.frequency,
             "resolved": row.resolved, "created_at": row.created_at, "resolved_at": row.resolved_at}
            for row in rows
        ]
    }


@router.post("/errors/{error_id}/resolve")
def resolve_error(
    error_id: int,
    ctx: AdminContext = Depends(require_permission("security:view")),
    db: Session = Depends(get_session),
):
    row = db.get(ErrorEvent, error_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Xato topilmadi")
    row.resolved = True
    row.resolved_by_user_id = ctx.user.id
    row.resolved_at = datetime.now(timezone.utc)
    db.add(AdminAuditLog(actor_user_id=ctx.user.id, action="error.resolved", details=f'{{"error_id":{error_id}}}'))
    db.commit()
    db.refresh(row)
    return {"id": row.id, "resolved": True}
