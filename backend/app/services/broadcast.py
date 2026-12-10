"""Broadcast creation, confirmation and batched sending.
Recipients: registered users (logged in through Telegram at least once), not blocked, not dev accounts.
A broadcast moves draft -> sending -> completed exactly once (conditional UPDATE guards double sends).
Limitation: if the process stops during 'sending', the record stays 'sending' and needs manual review."""
import asyncio
import json
from datetime import datetime, timezone

import httpx
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.config import settings
from app.core.broadcast_rules import (BATCH_INTERVAL_SECONDS, MAX_RETRIES_PER_MESSAGE, chunk,
                                      retry_delay_from_response, validate_content)
from app.db import SessionLocal
from app.models import Broadcast, User
from app.services.audit import write_audit

TELEGRAM_API = "https://api.telegram.org"


def recipient_query():
    return select(User.id, User.telegram_id).where(
        User.last_login_at.is_not(None),
        User.is_blocked.is_(False),
        User.is_dev_account.is_(False),
    )


def count_recipients(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(recipient_query().subquery())) or 0


def create_draft(db: Session, actor_user_id: int, text: str, image_url: str | None, buttons: list) -> Broadcast:
    body, image, parsed_buttons = validate_content(text, image_url, buttons)
    b = Broadcast(
        created_by_user_id=actor_user_id,
        text=body,
        image_url=image,
        buttons_json=json.dumps([{"text": x.text, "url": x.url} for x in parsed_buttons], ensure_ascii=False),
        status="draft",
        total_recipients=count_recipients(db),
    )
    db.add(b)
    db.commit()
    db.refresh(b)
    return b


def claim_for_sending(db: Session, broadcast_id: int, actor_user_id: int) -> bool:
    """Atomically moves draft -> sending. Returns False if it was already claimed."""
    result = db.execute(
        update(Broadcast)
        .where(Broadcast.id == broadcast_id, Broadcast.status == "draft")
        .values(status="sending", started_at=datetime.now(timezone.utc), total_recipients=count_recipients(db))
    )
    if result.rowcount != 1:
        db.rollback()
        return False
    write_audit(db, actor_user_id, "broadcast.send", reason=f"broadcast {broadcast_id}")
    db.commit()
    return True


def _payload(broadcast: Broadcast, chat_id: int) -> tuple[str, dict]:
    buttons = json.loads(broadcast.buttons_json or "[]")
    markup = {"inline_keyboard": [[{"text": b["text"], "url": b["url"]}] for b in buttons]} if buttons else None
    if broadcast.image_url:
        body = {"chat_id": chat_id, "photo": broadcast.image_url, "caption": broadcast.text}
        method = "sendPhoto"
    else:
        body = {"chat_id": chat_id, "text": broadcast.text, "disable_web_page_preview": True}
        method = "sendMessage"
    if markup:
        body["reply_markup"] = markup
    return method, body


async def _send_one(client: httpx.AsyncClient, token: str, method: str, body: dict) -> bool:
    for _ in range(MAX_RETRIES_PER_MESSAGE + 1):
        try:
            resp = await client.post(f"{TELEGRAM_API}/bot{token}/{method}", json=body, timeout=20.0)
        except httpx.HTTPError:
            return False
        try:
            data = resp.json()
        except ValueError:
            data = None
        if resp.status_code == 200 and isinstance(data, dict) and data.get("ok") is True:
            return True
        delay = retry_delay_from_response(resp.status_code, data)
        if delay is None:
            return False  # 403 (user blocked the bot), 400 (bad chat), etc.: not retryable
        await asyncio.sleep(delay)
    return False


async def run_broadcast(broadcast_id: int, client: httpx.AsyncClient | None = None) -> None:
    """Runs in the background after confirmation. Opens its own DB session."""
    token = settings.telegram_bot_token
    own_client = client is None
    client = client or httpx.AsyncClient()
    try:
        with SessionLocal() as db:
            broadcast = db.get(Broadcast, broadcast_id)
            if broadcast is None:
                return
            recipients = [(uid, tg) for uid, tg in db.execute(recipient_query()).all()]
            total = len(recipients)
            sent = failed = 0
            if not token:
                failed = total  # cannot send without a bot token
            else:
                for batch in chunk(recipients):
                    results = await asyncio.gather(*[
                        _send_one(client, token, *_payload(broadcast, tg)) for _, tg in batch
                    ])
                    sent += sum(1 for ok in results if ok)
                    failed += sum(1 for ok in results if not ok)
                    await asyncio.sleep(BATCH_INTERVAL_SECONDS)
            broadcast = db.get(Broadcast, broadcast_id)
            broadcast.total_recipients = total
            broadcast.sent_count = sent
            broadcast.failed_count = failed
            broadcast.status = "completed" if total == 0 or sent > 0 else "failed"
            broadcast.finished_at = datetime.now(timezone.utc)
            db.commit()
    finally:
        if own_client:
            await client.aclose()
