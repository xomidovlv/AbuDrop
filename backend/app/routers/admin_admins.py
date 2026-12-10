from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.permissions import PermissionDenied, ROLE_LABELS, Role, parse_role
from app.db import get_session
from app.deps import AdminContext, require_permission
from app.models import Admin, User
from app.schemas_admin import AdminAddIn, AdminOut, AdminPatchIn
from app.services.admins import add_or_reactivate_admin, change_admin

router = APIRouter(prefix="/api/admin/admins", tags=["admin", "admins"])


def _out(admin: Admin, user: User) -> AdminOut:
    role = parse_role(admin.role)
    return AdminOut(id=admin.id, user_id=user.id, telegram_id=user.telegram_id, username=user.username,
                    first_name=user.first_name, role=role.value, role_label=ROLE_LABELS[role],
                    is_active=admin.is_active, created_at=admin.created_at)


@router.get("", response_model=list[AdminOut])
def list_admins(ctx: AdminContext = Depends(require_permission("admins:view")), db: Session = Depends(get_session)):
    rows = db.execute(select(Admin, User).join(User, User.id == Admin.user_id).order_by(Admin.created_at)).all()
    return [_out(a, u) for a, u in rows]


@router.post("", response_model=AdminOut, status_code=201)
def add_admin(body: AdminAddIn, ctx: AdminContext = Depends(require_permission("admins:manage")),
              db: Session = Depends(get_session)):
    try:
        admin = add_or_reactivate_admin(db, ctx, body.telegram_id, Role(body.role))
    except PermissionDenied as exc:
        raise HTTPException(status_code=403, detail=exc.message)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    user = db.get(User, admin.user_id)
    return _out(admin, user)


@router.patch("/{admin_id}", response_model=AdminOut)
def patch_admin(admin_id: int, body: AdminPatchIn, ctx: AdminContext = Depends(require_permission("admins:manage")),
                db: Session = Depends(get_session)):
    admin = db.get(Admin, admin_id)
    if admin is None:
        raise HTTPException(status_code=404, detail="Admin topilmadi")
    if body.role is None and body.is_active is None:
        raise HTTPException(status_code=422, detail="O'zgartirish berilmagan")
    try:
        admin = change_admin(db, ctx, admin, Role(body.role) if body.role else None, body.is_active)
    except PermissionDenied as exc:
        raise HTTPException(status_code=403, detail=exc.message)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    user = db.get(User, admin.user_id)
    return _out(admin, user)
