from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.permissions import Role, check_grant, parse_role, would_leave_no_super_admin
from app.deps import AdminContext
from app.models import Admin, User
from app.services.audit import write_audit


def count_active_super_admins(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(Admin).where(
        Admin.role == Role.SUPER_ADMIN.value, Admin.is_active.is_(True))) or 0


def add_or_reactivate_admin(db: Session, actor: AdminContext, telegram_id: int, role: Role) -> Admin:
    user = db.scalar(select(User).where(User.telegram_id == telegram_id))
    if user is None:
        # The person has not opened the app yet. Create a placeholder; their first Telegram login fills it in.
        user = User(telegram_id=telegram_id)
        db.add(user)
        db.flush()
    check_grant(actor.role, actor.user.id, user.id)
    if user.is_blocked:
        raise ValueError("Bloklangan foydalanuvchiga admin huquqi berib bo'lmaydi. Avval blokdan chiqaring")
    admin = db.scalar(select(Admin).where(Admin.user_id == user.id))
    if admin is None:
        admin = Admin(user_id=user.id, role=role.value, is_active=True, created_by_user_id=actor.user.id)
        db.add(admin)
        action = "admin.add"
    else:
        admin.role = role.value
        admin.is_active = True
        action = "admin.reactivate"
    write_audit(db, actor.user.id, action, user.id, details={"role": role.value})
    db.commit()
    db.refresh(admin)
    return admin


def change_admin(db: Session, actor: AdminContext, admin: Admin, new_role: Role | None, new_active: bool | None) -> Admin:
    check_grant(actor.role, actor.user.id, admin.user_id)
    current = parse_role(admin.role)
    supers = count_active_super_admins(db)
    if would_leave_no_super_admin(supers, admin.is_active and current == Role.SUPER_ADMIN, new_role, new_active):
        raise ValueError("Oxirgi Super Admin'ni o'chirib yoki pasaytirib bo'lmaydi")
    changes = {}
    if new_role is not None and new_role != current:
        changes["role"] = {"from": current.value, "to": new_role.value}
        admin.role = new_role.value
    if new_active is not None and new_active != admin.is_active:
        changes["is_active"] = {"from": admin.is_active, "to": new_active}
        admin.is_active = new_active
    if changes:
        write_audit(db, actor.user.id, "admin.change", admin.user_id, details=changes)
    db.commit()
    db.refresh(admin)
    return admin
