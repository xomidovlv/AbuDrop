"""Steam public profile parsing (ISteamUser/GetPlayerSummaries). Needs STEAM_API_KEY at runtime.
Field names follow the documented GetPlayerSummaries response; unverified in this build."""
from dataclasses import dataclass


@dataclass(frozen=True)
class SteamProfile:
    steamid: str
    persona_name: str | None
    avatar_url: str | None
    profile_url: str | None
    visibility_state: int | None


def parse_player_summary(payload: dict, expected_steamid: str) -> SteamProfile | None:
    players = (((payload or {}).get("response") or {}).get("players")) or []
    for p in players:
        if isinstance(p, dict) and str(p.get("steamid")) == expected_steamid:
            vis = p.get("communityvisibilitystate")
            return SteamProfile(
                steamid=expected_steamid,
                persona_name=p.get("personaname") if isinstance(p.get("personaname"), str) else None,
                avatar_url=p.get("avatarfull") if isinstance(p.get("avatarfull"), str) else None,
                profile_url=p.get("profileurl") if isinstance(p.get("profileurl"), str) else None,
                visibility_state=vis if isinstance(vis, int) else None,
            )
    return None
