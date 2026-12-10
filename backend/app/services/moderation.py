from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.permissions import check_block_target, validate_block_reason
from app.deps import AdminContext
from app.models import Admin, User
from app.services.audit import write_audit
from app.services.inventory import cache_drop


def block_user(db: Session, actor: AdminContext, target: User, reason: str) -> User:
    target_is_admin = db.scalar(select(Admin.id).where(Admin.user_id == target.id, Admin.is_active.is_(True))) is not None
    check_block_target(actor.role, actor.user.id, target.id, target_is_admin)
    clean = validate_block_reason(reason)
    now = datetime.now(timezone.utc)
    target.is_blocked = True
    target.blocked_reason = clean
    target.blocked_by_user_id = actor.user.id
    target.blocked_at = now
    target.sessions_valid_after = now  # every token issued before now is revoked
    if target.steam_id64:
        cache_drop(target.steam_id64)
    write_audit(db, actor.user.id, "user.block", target.id, reason=clean)
    db.commit()
    db.refresh(target)
    return target


def unblock_user(db: Session, actor: AdminContext, target: User) -> User:
    if actor.user.id == target.id:
        raise PermissionError("O'zingizni blokdan chiqara olmaysiz")
    if not target.is_blocked:
        return target
    target.is_blocked = False
    target.blocked_reason = None
    target.blocked_by_user_id = None
    target.blocked_at = None
    # sessions_valid_after is kept: sessions revoked by the block stay revoked; the user logs in again.
    write_audit(db, actor.user.id, "user.unblock", target.id)
    db.commit()
    db.refresh(target)
    return target
