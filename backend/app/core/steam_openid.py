"""Steam OpenID 2.0 helpers (stdlib parsing + an async verification call).

Steam never sees the user's Steam password here: the user logs in on steamcommunity.com
and Steam redirects back with signed parameters. We verify those parameters with Steam
(check_authentication) before trusting the SteamID64.
"""
import re
from urllib.parse import urlencode

OPENID_ENDPOINT = "https://steamcommunity.com/openid/login"
OPENID_NS = "http://specs.openid.net/auth/2.0"
CLAIMED_ID_RE = re.compile(r"^https://steamcommunity\.com/openid/id/(\d{17})$")
REQUIRED_SIGNED = {"claimed_id", "identity", "return_to"}


class OpenIDError(ValueError):
    pass


def build_login_url(return_to: str, realm: str) -> str:
    """Steam's documented identifier_select flow (no Steam credentials are sent by us)."""
    params = {
        "openid.ns": OPENID_NS,
        "openid.mode": "checkid_setup",
        "openid.return_to": return_to,
        "openid.realm": realm,
        "openid.identity": "http://specs.openid.net/auth/2.0/identifier_select",
        "openid.claimed_id": "http://specs.openid.net/auth/2.0/identifier_select",
    }
    return f"{OPENID_ENDPOINT}?{urlencode(params)}"


def extract_steamid64(params: dict[str, str], expected_return_to: str) -> str:
    """Validate the structure of an id_res response and return the SteamID64.
    Raises OpenIDError on anything unexpected. Does NOT check the signature (see verify_with_steam)."""
    if params.get("openid.mode") != "id_res":
        raise OpenIDError("mode is not id_res")
    if params.get("openid.ns") != OPENID_NS:
        raise OpenIDError("unexpected namespace")
    if params.get("openid.op_endpoint") != OPENID_ENDPOINT:
        raise OpenIDError("unexpected OP endpoint")
    if params.get("openid.return_to") != expected_return_to:
        raise OpenIDError("return_to mismatch")
    claimed = params.get("openid.claimed_id", "")
    match = CLAIMED_ID_RE.match(claimed)
    if not match:
        raise OpenIDError("claimed_id is not a Steam identifier")
    if params.get("openid.identity") != claimed:
        raise OpenIDError("identity does not match claimed_id")
    signed = set((params.get("openid.signed") or "").split(","))
    if not REQUIRED_SIGNED <= signed:
        raise OpenIDError("required fields not signed")
    return match.group(1)


def check_authentication_body(params: dict[str, str]) -> dict[str, str]:
    body = {k: v for k, v in params.items() if k.startswith("openid.")}
    body["openid.mode"] = "check_authentication"
    return body


async def verify_with_steam(params: dict[str, str], client) -> bool:
    """POSTs check_authentication to Steam. Needs network access. Returns True only on is_valid:true."""
    resp = await client.post(OPENID_ENDPOINT, data=check_authentication_body(params), timeout=15.0)
    if resp.status_code != 200:
        return False
    return any(line.strip() == "is_valid:true" for line in resp.text.splitlines())
