import json

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.broadcast_rules import BroadcastValidationError
from app.db import get_session
from app.deps import AdminContext, require_permission
from app.models import Broadcast
from app.schemas_admin import BroadcastButtonIn, BroadcastConfirmIn, BroadcastDraftIn, BroadcastOut
from app.services.broadcast import claim_for_sending, create_draft, run_broadcast

router = APIRouter(prefix="/api/admin/broadcasts", tags=["admin", "broadcast"])


def _out(b: Broadcast) -> BroadcastOut:
    buttons = [BroadcastButtonIn(**x) for x in json.loads(b.buttons_json or "[]")]
    return BroadcastOut(id=b.id, text=b.text, image_url=b.image_url, buttons=buttons, status=b.status,
                        total_recipients=b.total_recipients, sent_count=b.sent_count, failed_count=b.failed_count,
                        created_at=b.created_at, started_at=b.started_at, finished_at=b.finished_at)


@router.get("", response_model=list[BroadcastOut])
def history(ctx: AdminContext = Depends(require_permission("broadcast:send")), db: Session = Depends(get_session)):
    rows = db.scalars(select(Broadcast).order_by(Broadcast.created_at.desc()).limit(100)).all()
    return [_out(b) for b in rows]


@router.post("", response_model=BroadcastOut, status_code=201)
def draft(body: BroadcastDraftIn, ctx: AdminContext = Depends(require_permission("broadcast:send")),
          db: Session = Depends(get_session)):
    """Creates a draft and reports how many users would receive it. Nothing is sent yet."""
    try:
        b = create_draft(db, ctx.user.id, body.text, body.image_url,
                         [x.model_dump() for x in body.buttons])
    except BroadcastValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    return _out(b)


@router.post("/{broadcast_id}/send", response_model=BroadcastOut, status_code=status.HTTP_202_ACCEPTED)
def confirm_and_send(broadcast_id: int, body: BroadcastConfirmIn, background: BackgroundTasks,
                     ctx: AdminContext = Depends(require_permission("broadcast:send")),
                     db: Session = Depends(get_session)):
    if body.confirm is not True:
        raise HTTPException(status_code=422, detail="Yuborishni tasdiqlash talab qilinadi")
    b = db.get(Broadcast, broadcast_id)
    if b is None:
        raise HTTPException(status_code=404, detail="Xabar topilmadi")
    if b.status != "draft":
        raise HTTPException(status_code=409, detail="Bu xabar allaqachon yuborilgan yoki yuborilmoqda")
    if not claim_for_sending(db, broadcast_id, ctx.user.id):
        raise HTTPException(status_code=409, detail="Bu xabar allaqachon yuborilmoqda")
    db.refresh(b)
    background.add_task(run_broadcast, broadcast_id)
    return _out(b)
