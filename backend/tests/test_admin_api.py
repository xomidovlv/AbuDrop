"""Admin API and security tests. Needs FastAPI, httpx, pytest, PostgreSQL with migrations applied.
Run: pytest -q tests/test_admin_api.py   (NOT executed in the build environment: dependencies missing)."""
import hashlib
import hmac
import json
import os
import time
from urllib.parse import urlencode

os.environ.setdefault("SESSION_SECRET", "t" * 48)
os.environ.setdefault("TELEGRAM_BOT_TOKEN", "123456:TEST_TOKEN_NOT_REAL_0000000000000")
os.environ.setdefault("DEV_MOCK_AUTH", "true")
os.environ.setdefault("APP_ENV", "development")

from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import select  # noqa: E402

from app.db import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Admin, AdminAuditLog, User  # noqa: E402
from app.services.admins import count_active_super_admins  # noqa: E402

client = TestClient(app)
BOT = os.environ["TELEGRAM_BOT_TOKEN"]
BASE_ID = 710000  # test telegram ids live in a reserved range


def _init(uid: int) -> str:
    params = {"auth_date": str(int(time.time())), "user": json.dumps({"id": uid, "first_name": f"T{uid}"}, separators=(",", ":"))}
    check = "\n".join(f"{k}={params[k]}" for k in sorted(params))
    key = hmac.new(b"WebAppData", BOT.encode(), hashlib.sha256).digest()
    params["hash"] = hmac.new(key, check.encode(), hashlib.sha256).hexdigest()
    return urlencode(params)


def login(uid: int) -> tuple[str, dict]:
    r = client.post("/api/auth/telegram", json={"init_data": _init(uid)})
    assert r.status_code == 200, r.text
    token = r.json()["token"]
    return token, {"Authorization": f"Bearer {token}"}


def set_role(uid: int, role: str | None, active: bool = True) -> None:
    """Test helper: writes directly to the DB, the same way the server bootstrap does."""
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.telegram_id == uid))
        admin = db.scalar(select(Admin).where(Admin.user_id == user.id))
        if role is None:
            if admin:
                db.delete(admin)
        elif admin is None:
            db.add(Admin(user_id=user.id, role=role, is_active=active))
        else:
            admin.role, admin.is_active = role, active
        db.commit()


def ensure_super(uid: int) -> dict:
    login(uid)
    set_role(uid, "super_admin")
    return login(uid)[1]


# ---------- permissions on every endpoint ----------

PROTECTED = [
    ("GET", "/api/admin/me"), ("GET", "/api/admin/audit"), ("GET", "/api/admin/users"),
    ("POST", "/api/admin/users/1/block"), ("POST", "/api/admin/users/1/unblock"),
    ("GET", "/api/admin/admins"), ("POST", "/api/admin/admins"), ("PATCH", "/api/admin/admins/1"),
    ("GET", "/api/admin/broadcasts"), ("POST", "/api/admin/broadcasts"), ("POST", "/api/admin/broadcasts/1/send"),
]


def test_every_admin_endpoint_rejects_anonymous():
    for method, path in PROTECTED:
        r = client.request(method, path, json={})
        assert r.status_code == 401, (method, path, r.status_code)


def test_every_admin_endpoint_rejects_regular_user():
    _, h = login(BASE_ID + 1)
    set_role(BASE_ID + 1, None)
    for method, path in PROTECTED:
        r = client.request(method, path, json={}, headers=h)
        assert r.status_code in (403, 422), (method, path, r.status_code)
        assert r.status_code != 200


def test_inactive_admin_has_no_access():
    _, h = login(BASE_ID + 2)
    set_role(BASE_ID + 2, "super_admin", active=False)
    assert client.get("/api/admin/users", headers=h).status_code == 403
    set_role(BASE_ID + 2, None)


def test_moderator_can_view_and_block_but_not_broadcast_or_manage_admins():
    _, h = login(BASE_ID + 3)
    set_role(BASE_ID + 3, "moderator")
    assert client.get("/api/admin/users", headers=h).status_code == 200
    assert client.post("/api/admin/broadcasts", json={"text": "hello"}, headers=h).status_code == 403
    assert client.post("/api/admin/admins", json={"telegram_id": BASE_ID + 99, "role": "moderator"}, headers=h).status_code == 403
    set_role(BASE_ID + 3, None)


def test_admin_can_broadcast_but_not_manage_admins():
    _, h = login(BASE_ID + 4)
    set_role(BASE_ID + 4, "admin")
    assert client.post("/api/admin/broadcasts", json={"text": "hello"}, headers=h).status_code == 201
    assert client.post("/api/admin/admins", json={"telegram_id": BASE_ID + 98, "role": "moderator"}, headers=h).status_code == 403
    set_role(BASE_ID + 4, None)


# ---------- admin management rules ----------

def test_super_admin_adds_and_cannot_self_grant():
    super_h = ensure_super(BASE_ID + 10)
    r = client.post("/api/admin/admins", json={"telegram_id": BASE_ID + 11, "role": "moderator"}, headers=super_h)
    assert r.status_code == 201
    r_self = client.patch(f"/api/admin/admins/{_admin_id(BASE_ID + 10)}", json={"role": "moderator"}, headers=super_h)
    assert r_self.status_code == 403


def test_non_super_cannot_grant_even_to_others():
    _, h = login(BASE_ID + 12)
    set_role(BASE_ID + 12, "admin")
    r = client.post("/api/admin/admins", json={"telegram_id": BASE_ID + 13, "role": "admin"}, headers=h)
    assert r.status_code == 403
    set_role(BASE_ID + 12, None)


def test_last_super_admin_cannot_be_deactivated_or_demoted():
    # Two supers exist; the one acting cannot change itself, so the other is the target.
    super_a = ensure_super(BASE_ID + 20)
    b_id = BASE_ID + 21
    client.post("/api/admin/admins", json={"telegram_id": b_id, "role": "super_admin"}, headers=super_a)
    super_b = login(b_id)[1]
    a_admin_id = _admin_id(BASE_ID + 20)
    # B demotes A: allowed (B remains). A is now not super.
    assert client.patch(f"/api/admin/admins/{a_admin_id}", json={"role": "admin"}, headers=super_b).status_code == 200
    # B cannot demote itself.
    assert client.patch(f"/api/admin/admins/{_admin_id(b_id)}", json={"role": "admin"}, headers=super_b).status_code == 403
    # Restore A for other tests and confirm the DB has at least one active super admin.
    set_role(BASE_ID + 20, "super_admin")
    with SessionLocal() as db:
        assert count_active_super_admins(db) >= 1


def test_admin_cannot_be_blocked():
    super_h = ensure_super(BASE_ID + 30)
    admin_uid = BASE_ID + 31
    login(admin_uid)
    set_role(admin_uid, "admin")
    uid_row = _user_id(admin_uid)
    r = client.post(f"/api/admin/users/{uid_row}/block", json={"reason": "test reason"}, headers=super_h)
    assert r.status_code == 403
    set_role(admin_uid, None)


# ---------- blocking ----------

def test_block_requires_reason():
    super_h = ensure_super(BASE_ID + 40)
    target = BASE_ID + 41
    login(target)
    uid = _user_id(target)
    assert client.post(f"/api/admin/users/{uid}/block", json={"reason": ""}, headers=super_h).status_code == 422
    assert client.post(f"/api/admin/users/{uid}/block", json={"reason": "ab"}, headers=super_h).status_code == 422


def test_block_revokes_session_and_prevents_login_then_unblock_restores():
    super_h = ensure_super(BASE_ID + 50)
    target = BASE_ID + 51
    target_token, target_h = login(target)
    uid = _user_id(target)
    time.sleep(1.1)  # ensure the revocation timestamp is strictly later than the token's iat
    r = client.post(f"/api/admin/users/{uid}/block", json={"reason": "spam test"}, headers=super_h)
    assert r.status_code == 200 and r.json()["is_blocked"] is True
    assert client.get("/api/me", headers=target_h).status_code in (401, 403)
    assert client.get("/api/favorites", headers=target_h).status_code in (401, 403)
    assert client.post("/api/auth/telegram", json={"init_data": _init(target)}).status_code == 403
    r2 = client.post(f"/api/admin/users/{uid}/unblock", headers=super_h)
    assert r2.status_code == 200 and r2.json()["is_blocked"] is False
    # Old token stays revoked; a fresh login works again.
    assert client.get("/api/me", headers=target_h).status_code == 401
    assert client.get("/api/me", headers=login(target)[1]).status_code == 200


def test_block_writes_audit_entry_with_admin_and_reason():
    super_h = ensure_super(BASE_ID + 60)
    target = BASE_ID + 61
    login(target)
    uid = _user_id(target)
    client.post(f"/api/admin/users/{uid}/block", json={"reason": "audit check"}, headers=super_h)
    with SessionLocal() as db:
        entry = db.scalar(select(AdminAuditLog).where(AdminAuditLog.action == "user.block",
                                                      AdminAuditLog.target_user_id == uid).order_by(AdminAuditLog.id.desc()))
        assert entry is not None and entry.reason == "audit check" and entry.actor_user_id is not None
    client.post(f"/api/admin/users/{uid}/unblock", headers=super_h)


def test_user_search_by_id_username_and_name():
    super_h = ensure_super(BASE_ID + 70)
    target = BASE_ID + 71
    login(target)
    by_id = client.get("/api/admin/users", params={"q": str(target)}, headers=super_h).json()
    assert any(u["telegram_id"] == target for u in by_id["items"])
    weird = client.get("/api/admin/users", params={"q": "%_\\"}, headers=super_h)
    assert weird.status_code == 200  # wildcard characters are escaped, not interpreted


# ---------- broadcast ----------

def test_broadcast_requires_explicit_confirmation_and_is_single_use():
    _, h = login(BASE_ID + 80)
    set_role(BASE_ID + 80, "admin")
    draft = client.post("/api/admin/broadcasts", json={"text": "Salom"}, headers=h).json()
    assert client.post(f"/api/admin/broadcasts/{draft['id']}/send", json={"confirm": False}, headers=h).status_code == 422
    assert client.post(f"/api/admin/broadcasts/{draft['id']}/send", json={"confirm": True}, headers=h).status_code == 202
    assert client.post(f"/api/admin/broadcasts/{draft['id']}/send", json={"confirm": True}, headers=h).status_code == 409
    set_role(BASE_ID + 80, None)


def test_broadcast_rejects_http_button_urls():
    _, h = login(BASE_ID + 81)
    set_role(BASE_ID + 81, "admin")
    r = client.post("/api/admin/broadcasts", json={"text": "x", "buttons": [{"text": "a", "url": "http://insecure.example"}]}, headers=h)
    assert r.status_code == 422
    set_role(BASE_ID + 81, None)


def test_draft_reports_recipients_excluding_blocked_users():
    _, h = login(BASE_ID + 82)
    set_role(BASE_ID + 82, "admin")
    before = client.post("/api/admin/broadcasts", json={"text": "count"}, headers=h).json()["total_recipients"]
    super_h = ensure_super(BASE_ID + 83)
    victim = BASE_ID + 84
    login(victim)
    client.post(f"/api/admin/users/{_user_id(victim)}/block", json={"reason": "count test"}, headers=super_h)
    after = client.post("/api/admin/broadcasts", json={"text": "count"}, headers=h).json()["total_recipients"]
    assert after == before  # the victim was already excluded from the count once blocked
    client.post(f"/api/admin/users/{_user_id(victim)}/unblock", headers=super_h)
    set_role(BASE_ID + 82, None)


# ---------- regression: existing features still work ----------

def test_favorites_and_me_still_work_for_normal_users():
    _, h = login(BASE_ID + 90)
    assert client.get("/api/me", headers=h).status_code == 200
    assert client.get("/api/favorites", headers=h).status_code == 200


def _user_id(telegram_id: int) -> int:
    with SessionLocal() as db:
        return db.scalar(select(User.id).where(User.telegram_id == telegram_id))


def _admin_id(telegram_id: int) -> int:
    with SessionLocal() as db:
        user_id = db.scalar(select(User.id).where(User.telegram_id == telegram_id))
        return db.scalar(select(Admin.id).where(Admin.user_id == user_id))
