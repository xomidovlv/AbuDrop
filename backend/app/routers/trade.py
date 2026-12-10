from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.config import settings
from app.core.crypto import CryptoError, decrypt_text, encrypt_text
from app.core.trade_url import TradeUrlError, mask_trade_url, validate_trade_url
from app.db import get_session
from app.deps import get_current_user
from app.models import User
from app.schemas_user import TradeUrlIn, TradeUrlOut

router = APIRouter(prefix="/api/steam/trade-url", tags=["steam", "trade"])


def _require_link(user: User) -> None:
    if not user.steam_id64:
        raise HTTPException(status_code=409, detail="Avval Steam hisobingizni ulang")


@router.get("", response_model=TradeUrlOut)
def get_trade_url(reveal: bool = Query(False), user: User = Depends(get_current_user)):
    if not user.trade_url_encrypted:
        return TradeUrlOut(has_trade_url=False)
    try:
        url = decrypt_text(user.trade_url_encrypted, settings.trade_url_encryption_key)
    except CryptoError:
        raise HTTPException(status_code=500, detail="Trade URL'ni o'qib bo'lmadi. Qayta kiriting.")
    return TradeUrlOut(has_trade_url=True, masked=mask_trade_url(url), url=url if reveal else None)


@router.put("", response_model=TradeUrlOut)
def save_trade_url(body: TradeUrlIn, user: User = Depends(get_current_user), db: Session = Depends(get_session)):
    _require_link(user)
    try:
        url = validate_trade_url(body.trade_url)
        encrypted = encrypt_text(url, settings.trade_url_encryption_key)
    except TradeUrlError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except CryptoError:
        raise HTTPException(status_code=503, detail="Shifrlash kaliti sozlanmagan")
    user.trade_url_encrypted = encrypted
    db.commit()
    return TradeUrlOut(has_trade_url=True, masked=mask_trade_url(url))


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def delete_trade_url(user: User = Depends(get_current_user), db: Session = Depends(get_session)):
    user.trade_url_encrypted = None
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
