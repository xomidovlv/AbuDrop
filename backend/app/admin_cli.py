"""Server-side bootstrap. Run on the server only, never over the API:
  python -m app.admin_cli bootstrap --telegram-id 123456789
Creates the first Super Admin. Refuses to run if an active Super Admin already exists."""
import argparse
import sys
from datetime import datetime, timezone

from sqlalchemy import select

from app.core.permissions import Role
from app.db import SessionLocal
from app.models import Admin, User
from app.services.admins import count_active_super_admins
from app.services.audit import write_audit


def bootstrap(telegram_id: int) -> str:
    with SessionLocal() as db:
        if count_active_super_admins(db) > 0:
            return "refused: an active Super Admin already exists"
        user = db.scalar(select(User).where(User.telegram_id == telegram_id))
        if user is None:
            user = User(telegram_id=telegram_id, created_at=datetime.now(timezone.utc))
            db.add(user)
            db.flush()
        admin = db.scalar(select(Admin).where(Admin.user_id == user.id))
        if admin is None:
            db.add(Admin(user_id=user.id, role=Role.SUPER_ADMIN.value, is_active=True))
        else:
            admin.role = Role.SUPER_ADMIN.value
            admin.is_active = True
        write_audit(db, None, "admin.bootstrap", user.id, details={"role": Role.SUPER_ADMIN.value})
        db.commit()
        return f"super admin set for telegram_id={telegram_id}"


def main() -> int:
    p = argparse.ArgumentParser(prog="app.admin_cli")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("bootstrap")
    b.add_argument("--telegram-id", type=int, required=True)
    args = p.parse_args()
    print(bootstrap(args.telegram_id))
    return 0


if __name__ == "__main__":
    sys.exit(main())
