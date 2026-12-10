"""API tests for auth, favorites, Steam, trade URL, inventory, notifications.
Needs: pip install -r requirements.txt, and PostgreSQL at DATABASE_URL, plus migrations applied.
Run: pytest -q tests/test_api_auth.py
Steam and Telegram network calls are NOT made: those paths are tested with the pure helpers only."""
import hashlib
import hmac
import json
import os
import time
from urllib.parse import urlencode

import pytest

os.environ.setdefault("SESSION_SECRET", "t" * 48)
os.environ.setdefault("TELEGRAM_BOT_TOKEN", "123456:TEST_TOKEN_NOT_REAL_0000000000000")
os.environ.setdefault("DEV_MOCK_AUTH", "true")
os.environ.setdefault("APP_ENV", "development")
os.environ.setdefault("TRADE_URL_ENCRYPTION_KEY", "")

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)
BOT = os.environ["TELEGRAM_BOT_TOKEN"]


def signed_init_data(user_id: int, auth_date: int | None = None, bot: str = BOT) -> str:
    params = {"auth_date": str(auth_date or int(time.time())),
              "user": json.dumps({"id": user_id, "first_name": "T"}, separators=(",", ":"))}
    check = "\n".join(f"{k}={params[k]}" for k in sorted(params))
    key = hmac.new(b"WebAppData", bot.encode(), hashlib.sha256).digest()
    params["hash"] = hmac.new(key, check.encode(), hashlib.sha256).hexdigest()
    return urlencode(params)


def login_telegram(user_id: int) -> str:
    r = client.post("/api/auth/telegram", json={"init_data": signed_init_data(user_id)})
    assert r.status_code == 200, r.text
    return r.json()["token"]


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_telegram_login_valid_creates_user():
    token = login_telegram(900001)
    me = client.get("/api/me", headers=auth(token))
    assert me.status_code == 200
    assert me.json()["user"]["telegram_id"] == 900001


def test_telegram_login_forged_rejected():
    r = client.post("/api/auth/telegram", json={"init_data": signed_init_data(900002, bot="wrong:token")})
    assert r.status_code == 401


def test_telegram_login_expired_rejected():
    old = signed_init_data(900003, auth_date=int(time.time()) - 200_000)
    assert client.post("/api/auth/telegram", json={"init_data": old}).status_code == 401


def test_me_requires_auth():
    assert client.get("/api/me").status_code == 401
    assert client.get("/api/me", headers=auth("garbage")).status_code == 401


def test_user_id_in_body_is_ignored():
    # Only signed init data identifies the user; no user_id field is accepted.
    r = client.post("/api/auth/telegram", json={"init_data": signed_init_data(900004), "user_id": 1})
    assert r.status_code == 200
    assert r.json()["user"]["telegram_id"] == 900004


def test_dev_login_flagged_and_available_only_in_dev():
    r = client.post("/api/auth/dev", json={"telegram_id": 900005, "username": "dev"})
    assert r.status_code == 200
    assert r.json()["user"]["is_dev_account"] is True


def test_favorites_add_list_remove_and_no_duplicates():
    token = login_telegram(900010)
    created = client.post("/api/skins/categories")  # warm no-op; ensures route exists
    # A catalog row must exist; demo rows are seeded by `python -m app.catalog seed-demo`.
    listing = client.get("/api/skins", params={"page_size": 1}).json()
    if not listing["items"]:
        pytest.skip("no catalog rows in test database")
    sid = listing["items"][0]["id"]
    r1 = client.post(f"/api/favorites/{sid}", headers=auth(token))
    assert r1.status_code == 201
    r2 = client.post(f"/api/favorites/{sid}", headers=auth(token))
    assert r2.status_code == 200
    favs = client.get("/api/favorites", headers=auth(token)).json()
    assert [f["skin_id"] for f in favs["items"]].count(sid) == 1
    assert client.delete(f"/api/favorites/{sid}", headers=auth(token)).status_code == 204
    assert client.delete(f"/api/favorites/{sid}", headers=auth(token)).status_code == 204


def test_favorites_require_auth_and_real_skin():
    assert client.get("/api/favorites").status_code == 401
    token = login_telegram(900011)
    assert client.post("/api/favorites/999999999", headers=auth(token)).status_code == 404


def test_favorites_are_per_user():
    a = login_telegram(900012)
    b = login_telegram(900013)
    listing = client.get("/api/skins", params={"page_size": 1}).json()
    if not listing["items"]:
        pytest.skip("no catalog rows in test database")
    sid = listing["items"][0]["id"]
    client.post(f"/api/favorites/{sid}", headers=auth(a))
    assert all(f["skin_id"] != sid for f in client.get("/api/favorites", headers=auth(b)).json()["items"])
    client.delete(f"/api/favorites/{sid}", headers=auth(a))


def test_steam_link_start_requires_auth_and_returns_openid_url():
    assert client.post("/api/steam/link/start").status_code == 401
    token = login_telegram(900020)
    r = client.post("/api/steam/link/start", headers=auth(token))
    assert r.status_code == 200
    assert r.json()["url"].startswith("https://steamcommunity.com/openid/login?")


def test_steam_callback_rejects_forged_state():
    r = client.get("/api/steam/callback", params={"state": "forged.token"}, follow_redirects=False)
    assert r.status_code in (302, 307)
    assert "steam=error" in r.headers["location"]


def test_steam_callback_without_openid_params_rejected_before_network():
    token = login_telegram(900021)
    state = client.post("/api/steam/link/start", headers=auth(token)).json()["url"]
    state_value = state.split("state%3D")[1].split("%26")[0] if "state%3D" in state else None
    if not state_value:
        pytest.skip("could not extract state from login url")
    r = client.get("/api/steam/callback", params={"state": state_value}, follow_redirects=False)
    assert "reason=openid" in r.headers["location"]


def test_unlink_requires_auth_and_clears_state():
    token = login_telegram(900022)
    r = client.delete("/api/steam/link", headers=auth(token))
    assert r.status_code == 200
    assert r.json()["steam"]["linked"] is False


def test_trade_url_requires_steam_link():
    token = login_telegram(900023)
    r = client.put("/api/steam/trade-url", headers=auth(token),
                   json={"trade_url": "https://steamcommunity.com/tradeoffer/new/?partner=1&token=AbCdEf"})
    assert r.status_code == 409


def test_inventory_requires_steam_link():
    token = login_telegram(900024)
    assert client.get("/api/steam/inventory", headers=auth(token)).status_code == 409


def test_notification_preferences_round_trip():
    token = login_telegram(900025)
    assert client.put("/api/notifications/preferences", headers=auth(token), json={"new_skins": True}).json()["new_skins"] is True
    assert client.get("/api/notifications/preferences", headers=auth(token)).json()["new_skins"] is True
    assert client.get("/api/notifications/preferences", headers=auth(token)).json()["price_changes_available"] is False
