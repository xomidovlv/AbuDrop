from datetime import timezone

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.core.permissions import PermissionDenied, Role, parse_role, role_has
from app.core.session import TokenError, verify_token
from app.db import get_session
from app.models import Admin, User

_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_session),
) -> User:
    """Every protected endpoint goes through here. Rejects unknown, expired, revoked and blocked sessions."""
    unauthorized = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Kirish talab qilinadi")
    if creds is None or not settings.session_secret:
        raise unauthorized
    try:
        payload = verify_token(creds.credentials, "session", settings.session_secret)
    except TokenError:
        raise unauthorized
    user = db.get(User, payload["sub"])
    if user is None:
        raise unauthorized
    if user.sessions_valid_after is not None:
        revoked_at = int(user.sessions_valid_after.replace(tzinfo=user.sessions_valid_after.tzinfo or timezone.utc).timestamp())
        if int(payload["iat"]) < revoked_at:
            raise unauthorized
    if user.is_blocked:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Hisobingiz bloklangan")
    return user


class AdminContext:
    def __init__(self, user: User, admin: Admin, role: Role):
        self.user = user
        self.admin = admin
        self.role = role


def active_admin(db: Session, user: User) -> Admin | None:
    """Admin rights are read from the database on every request, never from the token or the frontend."""
    return db.scalar(select(Admin).where(Admin.user_id == user.id, Admin.is_active.is_(True)))


def require_permission(permission: str):
    def dependency(user: User = Depends(get_current_user), db: Session = Depends(get_session)) -> AdminContext:
        admin = active_admin(db, user)
        if admin is None:
            raise HTTPException(status_code=403, detail="Admin huquqi talab qilinadi")
        role = parse_role(admin.role)
        if not role_has(role, permission):
            raise HTTPException(status_code=403, detail="Bu amal uchun ruxsat yo'q")
        return AdminContext(user, admin, role)

    return dependency
