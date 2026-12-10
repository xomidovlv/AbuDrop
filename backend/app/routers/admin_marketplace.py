import json
import math
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import String, func, or_, select
from sqlalchemy.orm import Session

from app.catalog.models import CatalogSkin
from app.db import get_session
from app.deps import AdminContext, require_permission
from app.models import AdminAuditLog, User
from app.models_marketplace import MarketplaceListing, Order, SellerBalance, Transaction
from app.schemas_marketplace_admin import AdminOrderOut, AdminOrderStatusIn
from app.schemas_admin import BlockIn
from app.services.moderation import block_user
from app.core.permissions import PermissionDenied

router = APIRouter(prefix="/api/admin", tags=["admin", "marketplace"])

ORDER_TRANSITIONS = {
    "pending": {"paid", "processing", "cancelled", "failed"},
    "paid": {"processing", "cancelled", "refund_pending", "failed"},
    "processing": {"completed", "cancelled", "refund_pending", "failed"},
    "refund_pending": {"refunded", "cancelled"},
    "cancelled": set(),
    "completed": {"refund_pending"},
    "refunded": set(),
    "failed": {"pending", "cancelled"},
}


def _normalize_status(value: str) -> str:
    return value.strip().lower().replace("-", "_")


def _order_out(db: Session, order: Order) -> AdminOrderOut:
    listing = db.get(MarketplaceListing, order.listing_id)
    buyer = db.get(User, order.buyer_user_id)
    seller = db.get(User, order.seller_user_id)
    skin = db.get(CatalogSkin, listing.skin_id) if listing else None
    return AdminOrderOut(
        id=order.id,
        listing_id=order.listing_id,
        buyer_user_id=order.buyer_user_id,
        buyer_telegram_id=buyer.telegram_id if buyer else None,
        seller_user_id=order.seller_user_id,
        seller_telegram_id=seller.telegram_id if seller else None,
        skin_id=listing.skin_id if listing else 0,
        skin_name=skin.name if skin else None,
        gross_amount=order.gross_amount,
        currency=order.currency,
        status=order.status,
        admin_note=order.admin_note,
        refund_reason=order.refund_reason,
        trade_confirmed_at=order.trade_confirmed_at,
        idempotency_key=order.idempotency_key,
        created_at=order.created_at,
        updated_at=order.updated_at,
    )


@router.get("/orders")
def list_orders(
    q: str | None = Query(default=None, max_length=64),
    status: str | None = Query(default=None, max_length=24),
    page: int = Query(default=1, ge=1, le=100_000),
    page_size: int = Query(default=25, ge=1, le=100),
    ctx: AdminContext = Depends(require_permission("orders:view")),
    db: Session = Depends(get_session),
):
    conds = []
    if status:
        normalized = _normalize_status(status)
        conds.append(Order.status == normalized)
    if q:
        term = f"%{q.lower()}%"
        conds.append(or_(
            func.cast(Order.id, String).like(term),
            func.lower(Order.idempotency_key).like(term),
        ))
    total = db.scalar(select(func.count()).select_from(Order).where(*conds)) or 0
    rows = db.scalars(
        select(Order).where(*conds).order_by(Order.created_at.desc(), Order.id.desc())
        .offset((page - 1) * page_size).limit(page_size)
    ).all()
    return {
        "items": [_order_out(db, row) for row in rows],
        "total": total,
        "page": page,
        "pages": max(1, math.ceil(total / page_size)),
    }


@router.get("/orders/{order_id}")
def get_order(
    order_id: int,
    ctx: AdminContext = Depends(require_permission("orders:view")),
    db: Session = Depends(get_session),
):
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Buyurtma topilmadi")
    transactions = db.scalars(
        select(Transaction).where(Transaction.order_id == order.id).order_by(Transaction.created_at.desc())
    ).all()
    out = _order_out(db, order).model_dump(mode="json")
    out["transactions"] = [
        {
            "id": tx.id,
            "provider": tx.provider,
            "provider_tx_id": tx.provider_tx_id,
            "amount": str(tx.amount),
            "currency": tx.currency,
            "status": tx.status,
            "verified_at": tx.verified_at.isoformat() if tx.verified_at else None,
            "created_at": tx.created_at.isoformat(),
        }
        for tx in transactions
    ]
    return out


@router.patch("/orders/{order_id}/status")
def change_order_status(
    order_id: int,
    body: AdminOrderStatusIn,
    ctx: AdminContext = Depends(require_permission("orders:manage")),
    db: Session = Depends(get_session),
):
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Buyurtma topilmadi")
    new_status = _normalize_status(body.status)
    if new_status not in set().union(*ORDER_TRANSITIONS.values()) and new_status not in ORDER_TRANSITIONS:
        raise HTTPException(status_code=422, detail="Noto'g'ri buyurtma statusi")
    if new_status not in ORDER_TRANSITIONS.get(order.status, set()):
        raise HTTPException(status_code=409, detail=f"{order.status} holatidan {new_status} holatiga o'tish mumkin emas")

    if new_status == "completed":
        verified_trade = body.trade_confirmed
        verified_tx = db.scalar(
            select(Transaction).where(
                Transaction.order_id == order.id,
                Transaction.status == "verified",
                Transaction.verified_at.is_not(None),
            )
        )
        if not verified_trade and verified_tx is None:
            raise HTTPException(status_code=409, detail="Buyurtmani yakunlash uchun tasdiqlangan to'lov yoki trade confirmation kerak")

    old_status = order.status
    if body.admin_note is not None:
        order.admin_note = body.admin_note.strip() or None
    if body.refund_reason is not None:
        order.refund_reason = body.refund_reason.strip() or None
    if body.trade_confirmed:
        order.trade_confirmed_at = datetime.now(timezone.utc)
    order.status = new_status
    db.add(AdminAuditLog(
        actor_user_id=ctx.user.id,
        action="order.status_changed",
        target_user_id=order.buyer_user_id,
        details=json.dumps({"order_id": order.id, "old_status": old_status, "new_status": new_status}, ensure_ascii=False),
    ))
    db.commit()
    db.refresh(order)
    return _order_out(db, order)


@router.get("/sellers")
def list_sellers(
    page: int = Query(default=1, ge=1, le=100_000),
    page_size: int = Query(default=25, ge=1, le=100),
    ctx: AdminContext = Depends(require_permission("orders:view")),
    db: Session = Depends(get_session),
):
    seller_ids = db.scalars(select(MarketplaceListing.seller_user_id).distinct()).all()
    total = len(seller_ids)
    paged_ids = seller_ids[(page - 1) * page_size:(page - 1) * page_size + page_size]
    items = []
    for seller_id in paged_ids:
        seller = db.get(User, seller_id)
        if seller is None:
            continue
        listings = db.scalar(select(func.count()).select_from(MarketplaceListing).where(MarketplaceListing.seller_user_id == seller_id)) or 0
        completed = db.scalar(select(func.count()).select_from(Order).where(Order.seller_user_id == seller_id, Order.status == "completed")) or 0
        cancelled = db.scalar(select(func.count()).select_from(Order).where(Order.seller_user_id == seller_id, Order.status == "cancelled")) or 0
        balance = db.scalar(select(SellerBalance).where(SellerBalance.user_id == seller_id))
        items.append({
            "user_id": seller.id,
            "telegram_id": seller.telegram_id,
            "username": seller.username,
            "first_name": seller.first_name,
            "is_blocked": seller.is_blocked,
            "listings_count": listings,
            "completed_orders": completed,
            "cancelled_orders": cancelled,
            "available_amount": str(balance.available_amount) if balance else "0.00",
            "pending_amount": str(balance.pending_amount) if balance else "0.00",
        })
    return {"items": items, "total": total, "page": page, "pages": max(1, math.ceil(total / page_size))}


@router.post("/sellers/{seller_id}/suspend")
def suspend_seller(
    seller_id: int,
    body: BlockIn,
    ctx: AdminContext = Depends(require_permission("users:block")),
    db: Session = Depends(get_session),
):
    seller = db.get(User, seller_id)
    if seller is None:
        raise HTTPException(status_code=404, detail="Sotuvchi topilmadi")
    if not db.scalar(select(func.count()).select_from(MarketplaceListing).where(MarketplaceListing.seller_user_id == seller_id)):
        raise HTTPException(status_code=404, detail="Bu foydalanuvchi sotuvchi emas")
    try:
        block_user(db, ctx, seller, body.reason)
    except PermissionDenied as exc:
        raise HTTPException(status_code=403, detail=exc.message)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return {"suspended": True, "seller_user_id": seller_id}
