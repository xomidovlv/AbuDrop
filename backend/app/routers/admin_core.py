import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.catalog.models import CatalogSkin
from app.config import settings
from app.core.permissions import ROLE_LABELS, parse_role, permissions_for
from app.db import get_session
from app.deps import AdminContext, active_admin, get_current_user, require_permission
from app.models import Admin, AdminAuditLog, Broadcast, Favorite, User
from app.models_marketplace import CommissionRecord, Order, Transaction
from app.schemas_admin import AdminMeOut, AuditOut, AuditPage
from app.services.prices import get_price_status

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/me", response_model=AdminMeOut)
def admin_me(user: User = Depends(get_current_user), db: Session = Depends(get_session)):
    """Tells the UI which sections to show. The server re-checks every protected endpoint anyway."""
    admin = active_admin(db, user)
    if admin is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Admin huquqi talab qilinadi")
    role = parse_role(admin.role)
    return AdminMeOut(user_id=user.id, telegram_id=user.telegram_id, role=role.value,
                      role_label=ROLE_LABELS[role], permissions=permissions_for(role))


@router.get("/audit", response_model=AuditPage)
def audit_log(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0, le=100_000),
    ctx: AdminContext = Depends(require_permission("audit:view")),
    db: Session = Depends(get_session),
):
    total = db.scalar(select(func.count()).select_from(AdminAuditLog)) or 0
    rows = db.scalars(select(AdminAuditLog).order_by(AdminAuditLog.created_at.desc(), AdminAuditLog.id.desc())
                      .offset(offset).limit(limit)).all()
    return AuditPage(items=[AuditOut(id=r.id, action=r.action, actor_user_id=r.actor_user_id,
                                     target_user_id=r.target_user_id, reason=r.reason, details=r.details,
                                     created_at=r.created_at) for r in rows], total=total)


@router.get("/stats")
def admin_stats(
    ctx: AdminContext = Depends(require_permission("users:view")),
    db: Session = Depends(get_session),
):
    reg_filter = or_(User.last_login_at.is_not(None), User.phone_verified.is_(True))
    total_users = db.scalar(select(func.count()).select_from(User).where(reg_filter)) or 0
    blocked_users = db.scalar(select(func.count()).select_from(User).where(reg_filter, User.is_blocked.is_(True))) or 0
    active_users = max(0, total_users - blocked_users)
    steam_accounts = db.scalar(select(func.count()).select_from(User).where(User.steam_id64.is_not(None))) or 0
    phone_verified_users = db.scalar(select(func.count()).select_from(User).where(User.phone_verified.is_(True))) or 0
    total_skins = db.scalar(select(func.count()).select_from(CatalogSkin)) or 0
    total_favorites = db.scalar(select(func.count()).select_from(Favorite)) or 0
    total_broadcasts = db.scalar(select(func.count()).select_from(Broadcast).where(Broadcast.status == "completed")) or 0
    total_admins = db.scalar(select(func.count()).select_from(Admin).where(Admin.is_active.is_(True))) or 0
    return {
        "total_users": total_users,
        "active_users": active_users,
        "blocked_users": blocked_users,
        "steam_accounts": steam_accounts,
        "phone_verified_users": phone_verified_users,
        "total_skins": total_skins,
        "total_favorites": total_favorites,
        "total_broadcasts": total_broadcasts,
        "total_admins": total_admins,
    }


@router.get("/analytics")
def admin_analytics(
    range_key: str = Query("30d", pattern="^(today|7d|30d|all)$"),
    ctx: AdminContext = Depends(require_permission("analytics.view")),
    db: Session = Depends(get_session),
):
    now = datetime.now(timezone.utc)
    if range_key == "today":
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        bucket_days = 1
    elif range_key == "7d":
        start = now - timedelta(days=7)
        bucket_days = 7
    elif range_key == "30d":
        start = now - timedelta(days=30)
        bucket_days = 30
    else:
        start = None
        bucket_days = 90

    user_filters = []
    order_filters = []
    favorite_filters = []
    if start is not None:
        user_filters.append(User.created_at >= start)
        order_filters.append(Order.created_at >= start)
        favorite_filters.append(Favorite.created_at >= start)

    new_users = db.scalar(select(func.count()).select_from(User).where(*user_filters)) or 0
    steam_users = db.scalar(select(func.count()).select_from(User).where(User.steam_id64.is_not(None), *user_filters)) or 0
    favorites = db.scalar(select(func.count()).select_from(Favorite).where(*favorite_filters)) or 0
    orders = db.scalar(select(func.count()).select_from(Order).where(*order_filters)) or 0
    completed_orders = db.scalar(select(func.count()).select_from(Order).where(Order.status == "completed", *order_filters)) or 0
    revenue = db.scalar(select(func.coalesce(func.sum(CommissionRecord.commission_amount), Decimal("0"))).where(
        *([CommissionRecord.created_at >= start] if start is not None else [])
    )) or Decimal("0")

    series = []
    for offset in range(bucket_days):
        day = (start if start is not None else now - timedelta(days=bucket_days - 1)).replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=offset)
        if start is None and bucket_days == 90:
            day = now - timedelta(days=89 - offset)
        next_day = day + timedelta(days=1)
        users_count = db.scalar(select(func.count()).select_from(User).where(User.created_at >= day, User.created_at < next_day)) or 0
        login_count = db.scalar(select(func.count()).select_from(User).where(User.last_login_at.is_not(None), User.last_login_at >= day, User.last_login_at < next_day)) or 0
        order_count = db.scalar(select(func.count()).select_from(Order).where(Order.created_at >= day, Order.created_at < next_day)) or 0
        series.append({"date": day.date().isoformat(), "new_users": users_count, "active_logins": login_count, "orders": order_count})

    return {
        "range": range_key,
        "tracked": {
            "new_users": new_users,
            "steam_linked_users": steam_users,
            "favorites": favorites,
            "orders": orders,
            "completed_orders": completed_orders,
            "commission_revenue": str(Decimal(revenue).quantize(Decimal("0.01"))),
        },
        "not_tracked": ["market_visits", "skin_views", "conversion_rate"],
        "series": series,
    }


@router.get("/steam-accounts")
def admin_steam_accounts(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0, le=100_000),
    ctx: AdminContext = Depends(require_permission("users:view")),
    db: Session = Depends(get_session),
):
    cond = User.steam_id64.is_not(None)
    total = db.scalar(select(func.count()).select_from(User).where(cond)) or 0
    rows = db.scalars(
        select(User).where(cond).order_by(User.steam_linked_at.desc().nullslast(), User.id.desc()).offset(offset).limit(limit)
    ).all()
    return {
        "total": total,
        "items": [
            {
                "id": u.id,
                "telegram_id": u.telegram_id,
                "username": u.username,
                "first_name": u.first_name,
                "steam_id64": u.steam_id64,
                "steam_username": u.steam_username,
                "steam_avatar": u.steam_avatar,
                "steam_linked_at": u.steam_linked_at,
                "has_trade_url": bool(u.trade_url_encrypted),
                "inventory_last_synced_at": u.inventory_last_synced_at,
            }
            for u in rows
        ],
    }


@router.get("/system")
def admin_system_status(
    ctx: AdminContext = Depends(require_permission("users:view")),
    db: Session = Depends(get_session),
):
    db_ok = True
    try:
        db.execute(select(1))
    except Exception:
        db_ok = False
    skin_count = db.scalar(select(func.count()).select_from(CatalogSkin)) or 0
    pricing = get_price_status()
    return {
        "backend": {"status": "online", "env": settings.app_env},
        "database": {"status": "online" if db_ok else "error"},
        "redis": {"configured": bool(settings.redis_url)},
        "telegram_bot": {"configured": bool(settings.telegram_bot_token)},
        "catalog": {"provider": "bymykel", "skins_count": skin_count},
        "steam_api": {"configured": bool(settings.steam_api_key)},
        "pricing": {
            "provider": pricing.provider,
            "configured": pricing.configured,
            "status": pricing.status,
            "items_count": pricing.items_count,
            "price_synced_at": pricing.price_synced_at,
            "fx_provider": pricing.fx_provider,
            "fx_rate_uzs": pricing.fx_rate_uzs,
            "fx_synced_at": pricing.fx_synced_at,
            "last_attempt_at": pricing.last_attempt_at,
            "last_error": pricing.last_error,
        },
        "inventory": {
            "linked_accounts": db.scalar(select(func.count()).select_from(User).where(User.steam_id64.is_not(None))) or 0,
            "synced_accounts": db.scalar(select(func.count()).select_from(User).where(User.inventory_last_synced_at.is_not(None))) or 0,
            "cache_configured": bool(settings.redis_url),
        },
    }
