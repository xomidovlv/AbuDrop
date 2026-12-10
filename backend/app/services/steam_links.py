"""Steam account link helpers shared by routers."""
from datetime import datetime, timezone

import httpx
from sqlalchemy.orm import Session

from app.config import settings
from app.core.steam_profile import parse_player_summary
from app.models import User

PLAYER_SUMMARY_URL = "https://api.steampowered.com/ISteamUser/GetPlayerSummaries/v2/"


async def fetch_profile(client: httpx.AsyncClient, steamid: str):
    """Returns SteamProfile or None. None also when STEAM_API_KEY is not configured."""
    if not settings.steam_api_key:
        return None
    resp = await client.get(PLAYER_SUMMARY_URL, params={"key": settings.steam_api_key, "steamids": steamid}, timeout=15.0)
    if resp.status_code != 200:
        return None
    try:
        return parse_player_summary(resp.json(), steamid)
    except ValueError:
        return None


def apply_steam_link(user: User, steamid: str, profile) -> None:
    user.steam_id64 = steamid
    user.steam_linked_at = datetime.now(timezone.utc)
    user.steam_username = profile.persona_name if profile else None
    user.steam_avatar = profile.avatar_url if profile else None
    user.steam_profile_url = profile.profile_url if profile else f"https://steamcommunity.com/profiles/{steamid}"


def clear_steam_link(user: User) -> None:
    user.steam_id64 = None
    user.steam_username = None
    user.steam_avatar = None
    user.steam_profile_url = None
    user.steam_linked_at = None
    user.trade_url_encrypted = None
    user.inventory_last_synced_at = None


def steam_already_linked_elsewhere(db: Session, steamid: str, user_id: int) -> bool:
    from sqlalchemy import select

    other = db.scalar(select(User.id).where(User.steam_id64 == steamid, User.id != user_id))
    return other is not None
