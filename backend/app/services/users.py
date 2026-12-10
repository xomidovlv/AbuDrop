from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.telegram import TelegramUser
from app.models import User


def upsert_telegram_user(db: Session, tg: TelegramUser, is_dev: bool = False) -> User:
    """Creates or updates a user from a VALIDATED Telegram identity only."""
    user = db.scalar(select(User).where(User.telegram_id == tg.id))
    now = datetime.now(timezone.utc)
    if user is None:
        user = User(telegram_id=tg.id, created_at=now)
        db.add(user)
    user.username = tg.username
    user.first_name = tg.first_name
    user.last_name = tg.last_name
    user.language_code = tg.language_code
    user.is_dev_account = is_dev
    user.last_login_at = now
    db.commit()
    db.refresh(user)
    return user
