from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_session
from app.deps import get_current_user
from app.models import User
from app.schemas_user import MeOut, NotificationPrefsIn, NotificationPrefsOut, SteamStatusOut, UserOut

router = APIRouter(prefix="/api", tags=["me"])


def steam_status(user: User) -> SteamStatusOut:
    linked = bool(user.steam_id64)
    return SteamStatusOut(
        linked=linked,
        steam_id64=user.steam_id64,
        username=user.steam_username,
        avatar=user.steam_avatar,
        profile_url=user.steam_profile_url,
        linked_at=user.steam_linked_at.isoformat() if user.steam_linked_at else None,
        has_trade_url=bool(user.trade_url_encrypted),
        profile_source="stored" if linked else None,
    )


@router.get("/me", response_model=MeOut)
def me(user: User = Depends(get_current_user)):
    return MeOut(user=UserOut.from_model(user), steam=steam_status(user),
                 new_skins_notifications=user.new_skins_notifications)


@router.get("/notifications/preferences", response_model=NotificationPrefsOut)
def get_prefs(user: User = Depends(get_current_user)):
    return NotificationPrefsOut(new_skins=user.new_skins_notifications)


@router.put("/notifications/preferences", response_model=NotificationPrefsOut)
def set_prefs(body: NotificationPrefsIn, user: User = Depends(get_current_user), db: Session = Depends(get_session)):
    user.new_skins_notifications = body.new_skins
    db.commit()
    return NotificationPrefsOut(new_skins=user.new_skins_notifications)
