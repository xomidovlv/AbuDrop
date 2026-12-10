"""Steam OpenID linking. The link flow is started by an authenticated app user; the signed `state`
token binds the callback to that user, so an attacker cannot link their Steam account to a victim's
session. The SteamID64 is taken only from Steam's verified response, never from the frontend."""
import secrets
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.core.errors import AppError
from app.core.session import TokenError, issue_token, verify_token
from app.core.steam_openid import OpenIDError, build_login_url, extract_steamid64, verify_with_steam
from app.db import get_session
from app.deps import get_current_user
from app.models import User
from app.routers.me import steam_status
from app.schemas_user import MeOut, SteamStatusOut, UserOut
from app.services.steam_links import (apply_steam_link, clear_steam_link, fetch_profile,
                                      steam_already_linked_elsewhere)
from app.services.inventory import cache_drop

router = APIRouter(prefix="/api/steam", tags=["steam"])

STATE_PURPOSE = "steam_link"
STATE_TTL = 600


def _callback_url(state: str) -> str:
    return f"{settings.public_base_url.rstrip('/')}/api/steam/callback?{urlencode({'state': state})}"


def _frontend(path: str, **params: str) -> str:
    q = urlencode(params)
    return f"{settings.frontend_url.rstrip('/')}{path}" + (f"?{q}" if q else "")


@router.post("/link/start")
def start_link(user: User = Depends(get_current_user)):
    """Returns the Steam login URL. The frontend navigates to it (it cannot add auth headers to a redirect)."""
    if len(settings.session_secret) < 32:
        raise HTTPException(status_code=500, detail="Server auth is not configured")
    state = issue_token(user.id, STATE_PURPOSE, settings.session_secret, STATE_TTL,
                        extra={"n": secrets.token_urlsafe(12)})
    realm = settings.public_base_url.rstrip("/") + "/"
    return {"url": build_login_url(_callback_url(state), realm)}


@router.get("/callback")
async def steam_callback(request: Request, state: str = Query(default=""), db: Session = Depends(get_session)):
    try:
        payload = verify_token(state, STATE_PURPOSE, settings.session_secret)
    except TokenError:
        return RedirectResponse(_frontend("/profile", steam="error", reason="state"))
    user = db.get(User, payload["sub"])
    if user is None:
        return RedirectResponse(_frontend("/profile", steam="error", reason="user"))

    openid_params = {k: v for k, v in request.query_params.items() if k.startswith("openid.")}
    try:
        steamid = extract_steamid64(openid_params, _callback_url(state))
    except OpenIDError:
        return RedirectResponse(_frontend("/profile", steam="error", reason="openid"))

    async with httpx.AsyncClient() as client:
        try:
            valid = await verify_with_steam(openid_params, client)
        except httpx.HTTPError:
            return RedirectResponse(_frontend("/profile", steam="error", reason="steam_unreachable"))
        if not valid:
            return RedirectResponse(_frontend("/profile", steam="error", reason="signature"))
        if steam_already_linked_elsewhere(db, steamid, user.id):
            return RedirectResponse(_frontend("/profile", steam="error", reason="already_linked"))
        profile = await fetch_profile(client, steamid)

    apply_steam_link(user, steamid, profile)
    db.commit()
    return RedirectResponse(_frontend("/profile", steam="linked"))


@router.get("/status", response_model=SteamStatusOut)
def status_(user: User = Depends(get_current_user)):
    return steam_status(user)


@router.delete("/link", response_model=MeOut)
def unlink(user: User = Depends(get_current_user), db: Session = Depends(get_session)):
    if user.steam_id64:
        cache_drop(user.steam_id64)
    clear_steam_link(user)
    db.commit()
    return MeOut(user=UserOut.from_model(user), steam=steam_status(user),
                 new_skins_notifications=user.new_skins_notifications)
