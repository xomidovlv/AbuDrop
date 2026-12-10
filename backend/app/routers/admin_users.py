import math

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.config import settings
from app.core.crypto import CryptoError, decrypt_text
from app.core.permissions import PermissionDenied, role_has
from app.core.phone import PhoneValidationError, hash_phone, normalize_phone_e164
from app.db import get_session
from app.deps import AdminContext, require_permission
from app.models import User
from app.schemas_admin import AdminUserOut, BlockIn, UserPage
from app.services.moderation import block_user, unblock_user

router = APIRouter(prefix="/api/admin/users", tags=["admin", "users"])


def _escape_like(term: str) -> str:
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _out(u: User, include_phone: bool = False) -> AdminUserOut:
    phone: str | None = None
    if include_phone and u.phone_number_encrypted:
        try:
            phone = decrypt_text(u.phone_number_encrypted, settings.trade_url_encryption_key)
        except CryptoError:
            phone = None
    return AdminUserOut(id=u.id, telegram_id=u.telegram_id, username=u.username, first_name=u.first_name,
                        last_name=u.last_name, is_blocked=u.is_blocked, blocked_reason=u.blocked_reason,
                        blocked_at=u.blocked_at, blocked_by_user_id=u.blocked_by_user_id,
                        last_login_at=u.last_login_at, created_at=u.created_at,
                        phone_verified=u.phone_verified, registered_at=u.registered_at, phone_number=phone)


def _load_target(db: Session, user_id: int) -> User:
    target = db.get(User, user_id)
    if target is None or target.last_login_at is None:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi")
    return target


@router.get("", response_model=UserPage)
def list_users(
    q: str | None = Query(None, max_length=64),
    status: str = Query("all", pattern="^(all|active|blocked)$"),
    page: int = Query(1, ge=1, le=100_000),
    page_size: int = Query(25, ge=1, le=100),
    ctx: AdminContext = Depends(require_permission("users:view")),
    db: Session = Depends(get_session),
):
    can_view_phone = role_has(ctx.role, "users:view_phone")
    conds = [or_(User.last_login_at.is_not(None), User.phone_verified.is_(True))]  # registered users only
    if status == "blocked":
        conds.append(User.is_blocked.is_(True))
    elif status == "active":
        conds.append(User.is_blocked.is_(False))
    term = (q or "").strip().lstrip("@")
    if term:
        pattern = f"%{_escape_like(term.lower())}%"
        name_match = or_(
            func.lower(User.username).like(pattern, escape="\\"),
            func.lower(User.first_name).like(pattern, escape="\\"),
            func.lower(User.last_name).like(pattern, escape="\\"),
        )
        clauses = [name_match]
        if term.isdigit():
            clauses.append(User.telegram_id == int(term))
        if can_view_phone:
            try:
                e164 = normalize_phone_e164(q)
                clauses.append(User.phone_number_hash == hash_phone(e164, settings.session_secret))
            except PhoneValidationError:
                pass
        conds.append(or_(*clauses))
    total = db.scalar(select(func.count()).select_from(User).where(*conds)) or 0
    rows = db.scalars(select(User).where(*conds).order_by(User.last_login_at.desc().nullslast(), User.id.desc())
                      .offset((page - 1) * page_size).limit(page_size)).all()
    return UserPage(items=[_out(u, include_phone=can_view_phone) for u in rows], total=total, page=page,
                    pages=max(1, math.ceil(total / page_size)))


@router.post("/{user_id}/block", response_model=AdminUserOut)
def block(user_id: int, body: BlockIn, ctx: AdminContext = Depends(require_permission("users:block")),
          db: Session = Depends(get_session)):
    target = _load_target(db, user_id)
    try:
        target = block_user(db, ctx, target, body.reason)
    except PermissionDenied as exc:
        raise HTTPException(status_code=403, detail=exc.message)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return _out(target)


@router.post("/{user_id}/unblock", response_model=AdminUserOut)
def unblock(user_id: int, ctx: AdminContext = Depends(require_permission("users:block")),
            db: Session = Depends(get_session)):
    target = _load_target(db, user_id)
    try:
        target = unblock_user(db, ctx, target)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    return _out(target)
