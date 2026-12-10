from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.config import settings
from app.core.session import issue_token
from app.core.telegram import InitDataError, validate_init_data
from sqlalchemy import select

from app.db import get_session
from app.models import User
from app.schemas_user import AuthOut, AuthConfigOut, DevLoginIn, TelegramLoginIn, UserOut
from app.services.users import upsert_telegram_user

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _require_secret() -> str:
    if len(settings.session_secret) < 32:
        raise HTTPException(status_code=500, detail="Server auth is not configured (SESSION_SECRET)")
    return settings.session_secret


@router.get("/config", response_model=AuthConfigOut)
def auth_config():
    return AuthConfigOut(
        telegram_auth=bool(settings.telegram_bot_token),
        dev_mock_auth=settings.dev_mock_auth and settings.app_env == "development",
    )


@router.post("/telegram", response_model=AuthOut)
def login_telegram(body: TelegramLoginIn, db: Session = Depends(get_session)):
    """Verifies the signed Telegram initData. The identity is never taken from the request body."""
    if not settings.telegram_bot_token:
        raise HTTPException(status_code=503, detail="Telegram auth is not configured")
    try:
        tg = validate_init_data(body.init_data, settings.telegram_bot_token, settings.telegram_init_data_max_age)
    except InitDataError:
        raise HTTPException(status_code=401, detail="Telegram ma'lumoti yaroqsiz")
    existing = db.scalar(select(User).where(User.telegram_id == tg.id))
    if existing is not None and existing.is_blocked:
        raise HTTPException(status_code=403, detail="Hisobingiz bloklangan")
    user = upsert_telegram_user(db, tg)
    token = issue_token(user.id, "session", _require_secret(), settings.session_ttl_seconds)
    return AuthOut(token=token, user=UserOut.from_model(user))


@router.post("/dev", response_model=AuthOut)
def login_dev(body: DevLoginIn, db: Session = Depends(get_session)):
    """DEVELOPMENT ONLY. Not Telegram authentication. Disabled unless APP_ENV=development and DEV_MOCK_AUTH=true.
    Creates a clearly flagged dev account."""
    if not (settings.dev_mock_auth and settings.app_env == "development"):
        raise HTTPException(status_code=404, detail="Not found")
    from app.core.telegram import TelegramUser
    from datetime import datetime, timezone

    tg = TelegramUser(id=body.telegram_id, username=body.username, first_name="Dev", last_name=None,
                      language_code="uz", auth_date=int(datetime.now(timezone.utc).timestamp()))
    existing = db.scalar(select(User).where(User.telegram_id == tg.id))
    if existing is not None and existing.is_blocked:
        raise HTTPException(status_code=403, detail="Hisobingiz bloklangan")
    user = upsert_telegram_user(db, tg, is_dev=True)
    token = issue_token(user.id, "session", _require_secret(), settings.session_ttl_seconds)
    return AuthOut(token=token, user=UserOut.from_model(user))
