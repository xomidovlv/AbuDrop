"""Telegram notification sending and dedupe. A notification is recorded only after Telegram
confirms the send, so a failed send can be retried. Price-change notifications are NOT
implemented: the catalog has no price data."""
import httpx
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.config import settings
from app.models import NotificationLog, User

TELEGRAM_API = "https://api.telegram.org"


class NotificationError(RuntimeError):
    pass


async def send_telegram_message(client: httpx.AsyncClient, chat_id: int, text: str) -> bool:
    token = settings.telegram_bot_token
    if not token:
        raise NotificationError("TELEGRAM_BOT_TOKEN is not configured")
    resp = await client.post(
        f"{TELEGRAM_API}/bot{token}/sendMessage",
        json={"chat_id": chat_id, "text": text, "disable_web_page_preview": True},
        timeout=15.0,
    )
    try:
        return resp.status_code == 200 and resp.json().get("ok") is True
    except ValueError:
        return False


def format_new_skins(names: list[str]) -> str:
    shown = names[:10]
    lines = ["ABUDROP: yangi skinlar qo'shildi:"] + [f"• {n}" for n in shown]
    if len(names) > len(shown):
        lines.append(f"…va yana {len(names) - len(shown)} ta")
    return "\n".join(lines)


def users_for_new_skins(db: Session) -> list[User]:
    return list(db.scalars(select(User).where(User.new_skins_notifications.is_(True), User.is_dev_account.is_(False), User.is_blocked.is_(False))))


async def notify_new_skins(db: Session, client: httpx.AsyncClient, new_names: list[str], dedupe_batch: str) -> dict:
    """Sends one batched message per opted-in user. dedupe_batch identifies the sync batch."""
    report = {"sent": 0, "skipped_duplicate": 0, "failed": 0}
    if not new_names:
        return report
    text = format_new_skins(new_names)
    for user in users_for_new_skins(db):
        key = f"new_skins:{dedupe_batch}"
        already = db.scalar(select(NotificationLog.id).where(NotificationLog.user_id == user.id, NotificationLog.dedupe_key == key))
        if already:
            report["skipped_duplicate"] += 1
            continue
        try:
            ok = await send_telegram_message(client, user.telegram_id, text)
        except (NotificationError, httpx.HTTPError):
            ok = False
        if ok:
            db.execute(insert(NotificationLog).values(user_id=user.id, kind="new_skins", dedupe_key=key))
            db.commit()
            report["sent"] += 1
        else:
            report["failed"] += 1
    return report
