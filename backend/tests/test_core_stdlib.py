"""Stdlib-only tests for security-critical logic. Run: python -m tests.test_core_stdlib
These do NOT contact Telegram, Steam or any network service. The Telegram test vector is
produced by the same algorithm the implementation uses, so it proves internal consistency
only. Verify against a real Telegram Mini App initData sample before relying on it."""
import hashlib
import hmac
import json
import time
import unittest
from urllib.parse import urlencode

from app.core.session import TokenError, issue_token, verify_token
from app.core.steam_inventory import parse_inventory_page
from app.core.steam_openid import (
    OPENID_ENDPOINT,
    OPENID_NS,
    OpenIDError,
    build_login_url,
    check_authentication_body,
    extract_steamid64,
)
from app.core.steam_profile import parse_player_summary
from app.core.telegram import InitDataError, validate_init_data
from app.core.trade_url import TradeUrlError, mask_trade_url, validate_trade_url

BOT_TOKEN = "123456:TEST_TOKEN_NOT_REAL_0000000000000"
SECRET = "x" * 40
RETURN_TO = "https://api.example.test/api/steam/callback"


def make_init_data(bot_token: str, auth_date: int, user: dict, extra: dict | None = None) -> str:
    params = {"auth_date": str(auth_date), "user": json.dumps(user, separators=(",", ":")),
              "query_id": "AAH_TEST"}
    params.update(extra or {})
    check = "\n".join(f"{k}={params[k]}" for k in sorted(params))
    secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    params["hash"] = hmac.new(secret_key, check.encode(), hashlib.sha256).hexdigest()
    return urlencode(params)


class TelegramTests(unittest.TestCase):
    NOW = 1_800_000_000
    USER = {"id": 42, "first_name": "Ali", "username": "ali_test", "language_code": "uz"}

    def test_valid_init_data_accepted(self):
        raw = make_init_data(BOT_TOKEN, self.NOW - 10, self.USER)
        u = validate_init_data(raw, BOT_TOKEN, now=self.NOW)
        self.assertEqual(u.id, 42)
        self.assertEqual(u.username, "ali_test")

    def test_wrong_bot_token_rejected(self):
        raw = make_init_data(BOT_TOKEN, self.NOW - 10, self.USER)
        with self.assertRaisesRegex(InitDataError, "invalid signature"):
            validate_init_data(raw, "999:OTHER", now=self.NOW)

    def test_tampered_user_rejected(self):
        raw = make_init_data(BOT_TOKEN, self.NOW - 10, self.USER)
        tampered = raw.replace("42", "43", 1)
        with self.assertRaises(InitDataError):
            validate_init_data(tampered, BOT_TOKEN, now=self.NOW)

    def test_expired_rejected(self):
        raw = make_init_data(BOT_TOKEN, self.NOW - 90_000, self.USER)
        with self.assertRaisesRegex(InitDataError, "expired"):
            validate_init_data(raw, BOT_TOKEN, max_age_seconds=86_400, now=self.NOW)

    def test_future_auth_date_rejected(self):
        raw = make_init_data(BOT_TOKEN, self.NOW + 3600, self.USER)
        with self.assertRaisesRegex(InitDataError, "future"):
            validate_init_data(raw, BOT_TOKEN, now=self.NOW)

    def test_missing_hash_rejected(self):
        with self.assertRaisesRegex(InitDataError, "hash missing"):
            validate_init_data("auth_date=1&user=%7B%7D", BOT_TOKEN, now=self.NOW)

    def test_empty_and_oversized_rejected(self):
        with self.assertRaises(InitDataError):
            validate_init_data("", BOT_TOKEN, now=self.NOW)
        with self.assertRaises(InitDataError):
            validate_init_data("a" * 5000, BOT_TOKEN, now=self.NOW)

    def test_duplicate_keys_rejected(self):
        raw = make_init_data(BOT_TOKEN, self.NOW - 10, self.USER) + "&auth_date=1"
        with self.assertRaisesRegex(InitDataError, "duplicate"):
            validate_init_data(raw, BOT_TOKEN, now=self.NOW)

    def test_missing_bot_token_rejected(self):
        raw = make_init_data(BOT_TOKEN, self.NOW - 10, self.USER)
        with self.assertRaisesRegex(InitDataError, "bot token"):
            validate_init_data(raw, "", now=self.NOW)

    def test_user_id_must_be_positive_int(self):
        raw = make_init_data(BOT_TOKEN, self.NOW - 10, {"id": "42"})
        with self.assertRaisesRegex(InitDataError, "user id"):
            validate_init_data(raw, BOT_TOKEN, now=self.NOW)


class SessionTests(unittest.TestCase):
    NOW = 1_800_000_000

    def test_round_trip(self):
        tok = issue_token(7, "session", SECRET, 3600, now=self.NOW)
        self.assertEqual(verify_token(tok, "session", SECRET, now=self.NOW + 10)["sub"], 7)

    def test_expired(self):
        tok = issue_token(7, "session", SECRET, 60, now=self.NOW)
        with self.assertRaisesRegex(TokenError, "expired"):
            verify_token(tok, "session", SECRET, now=self.NOW + 61)

    def test_wrong_purpose_rejected(self):
        tok = issue_token(7, "steam_link", SECRET, 600, now=self.NOW)
        with self.assertRaisesRegex(TokenError, "purpose"):
            verify_token(tok, "session", SECRET, now=self.NOW)

    def test_bad_signature_rejected(self):
        tok = issue_token(7, "session", SECRET, 600, now=self.NOW)
        body, sig = tok.split(".")
        forged = body + "." + ("A" if sig[0] != "A" else "B") + sig[1:]
        with self.assertRaises(TokenError):
            verify_token(forged, "session", SECRET, now=self.NOW)

    def test_other_secret_rejected(self):
        tok = issue_token(7, "session", SECRET, 600, now=self.NOW)
        with self.assertRaises(TokenError):
            verify_token(tok, "session", "y" * 40, now=self.NOW)

    def test_short_secret_refused(self):
        with self.assertRaises(TokenError):
            issue_token(7, "session", "short", 600, now=self.NOW)


class SteamOpenIDTests(unittest.TestCase):
    STEAMID = "76561198000000001"

    def good_params(self, **overrides):
        p = {
            "openid.ns": OPENID_NS,
            "openid.mode": "id_res",
            "openid.op_endpoint": OPENID_ENDPOINT,
            "openid.claimed_id": f"https://steamcommunity.com/openid/id/{self.STEAMID}",
            "openid.identity": f"https://steamcommunity.com/openid/id/{self.STEAMID}",
            "openid.return_to": RETURN_TO,
            "openid.signed": "signed,op_endpoint,claimed_id,identity,return_to,response_nonce",
            "openid.sig": "AAAA",
        }
        p.update(overrides)
        return p

    def test_login_url_contains_expected_params(self):
        url = build_login_url(RETURN_TO, "https://api.example.test/")
        self.assertTrue(url.startswith(OPENID_ENDPOINT + "?"))
        self.assertIn("openid.mode=checkid_setup", url)
        self.assertIn("openid.return_to=https%3A%2F%2Fapi.example.test%2Fapi%2Fsteam%2Fcallback", url)

    def test_valid_response_yields_steamid(self):
        self.assertEqual(extract_steamid64(self.good_params(), RETURN_TO), self.STEAMID)

    def test_return_to_mismatch_rejected(self):
        with self.assertRaisesRegex(OpenIDError, "return_to"):
            extract_steamid64(self.good_params(), "https://evil.example/cb")

    def test_claimed_id_must_be_steam(self):
        bad = "https://evil.example/openid/id/" + self.STEAMID
        with self.assertRaisesRegex(OpenIDError, "claimed_id"):
            extract_steamid64(self.good_params(**{"openid.claimed_id": bad, "openid.identity": bad}), RETURN_TO)

    def test_identity_must_match_claimed(self):
        other = f"https://steamcommunity.com/openid/id/76561198000000999"
        with self.assertRaisesRegex(OpenIDError, "identity"):
            extract_steamid64(self.good_params(**{"openid.identity": other}), RETURN_TO)

    def test_unsigned_claimed_id_rejected(self):
        with self.assertRaisesRegex(OpenIDError, "signed"):
            extract_steamid64(self.good_params(**{"openid.signed": "op_endpoint,return_to"}), RETURN_TO)

    def test_wrong_mode_rejected(self):
        with self.assertRaisesRegex(OpenIDError, "mode"):
            extract_steamid64(self.good_params(**{"openid.mode": "cancel"}), RETURN_TO)

    def test_wrong_op_endpoint_rejected(self):
        with self.assertRaisesRegex(OpenIDError, "OP"):
            extract_steamid64(self.good_params(**{"openid.op_endpoint": "https://evil/login"}), RETURN_TO)

    def test_check_authentication_body(self):
        body = check_authentication_body(self.good_params())
        self.assertEqual(body["openid.mode"], "check_authentication")
        self.assertEqual(body["openid.sig"], "AAAA")


class TradeUrlTests(unittest.TestCase):
    GOOD = "https://steamcommunity.com/tradeoffer/new/?partner=123456789&token=AbC_d-E1"

    def test_valid(self):
        self.assertEqual(validate_trade_url(self.GOOD), self.GOOD)

    def test_whitespace_trimmed(self):
        self.assertEqual(validate_trade_url("  " + self.GOOD + " "), self.GOOD)

    def test_wrong_host_rejected(self):
        with self.assertRaises(TradeUrlError):
            validate_trade_url(self.GOOD.replace("steamcommunity.com", "steamcommunlty.com"))

    def test_http_rejected(self):
        with self.assertRaises(TradeUrlError):
            validate_trade_url(self.GOOD.replace("https", "http"))

    def test_non_string_rejected(self):
        with self.assertRaises(TradeUrlError):
            validate_trade_url(None)  # type: ignore[arg-type]

    def test_mask_hides_token(self):
        masked = mask_trade_url(self.GOOD)
        self.assertNotIn("AbC_d-E1", masked)
        self.assertIn("E1", masked)


class InventoryParseTests(unittest.TestCase):
    # SYNTHETIC payload shaped like the documented structure. It checks parser behaviour only.
    # It is NOT real inventory data and must never be shown to users.
    PAYLOAD = {
        "assets": [
            {"appid": 730, "contextid": "2", "assetid": "111", "classid": "C1", "instanceid": "I1", "amount": "1"},
            {"appid": 730, "contextid": "2", "assetid": "222", "classid": "C9", "instanceid": "0", "amount": "1"},
        ],
        "descriptions": [
            {
                "classid": "C1", "instanceid": "I1", "name": "SYNTHETIC Skin", "market_hash_name": "SYNTHETIC Skin (Factory New)",
                "icon_url": "abc", "tradable": 1, "marketable": True, "type": "Rifle",
                "tags": [{"category": "Weapon", "localized_tag_name": "SYNTHETIC Rifle"},
                         {"category": "Exterior", "localized_tag_name": "Factory New"}],
                "actions": [{"link": "steam://run/730//+csgo_econ_action_preview%20%owner_steamid%A%assetid%D1"}],
            }
        ],
        "more_items": 1,
        "last_assetid": "222",
    }

    def test_items_mapped_and_inspect_link_filled(self):
        items, cursor, more = parse_inventory_page(self.PAYLOAD, "76561198000000001")
        self.assertEqual(len(items), 2)
        first = items[0]
        self.assertEqual(first.weapon, "SYNTHETIC Rifle")
        self.assertEqual(first.exterior, "Factory New")
        self.assertTrue(first.tradable)
        self.assertEqual(first.inspect_link, "steam://run/730//+csgo_econ_action_preview%2076561198000000001A111D1")

    def test_missing_description_yields_nulls(self):
        items, _, _ = parse_inventory_page(self.PAYLOAD, "76561198000000001")
        self.assertIsNone(items[1].name)
        self.assertIsNone(items[1].exterior)
        self.assertIsNone(items[1].inspect_link)

    def test_amount_and_pagination_more_start_are_parsed(self):
        payload = dict(self.PAYLOAD)
        payload["more_start"] = "111"
        payload["last_assetid"] = "222"
        payload["total_inventory_count"] = 25
        items, cursor, more = parse_inventory_page(payload, "76561198000000001")
        self.assertEqual(items[0].amount, 1)
        self.assertEqual(cursor, "111")
        self.assertTrue(more)

    def test_pagination_cursor(self):
        _, cursor, more = parse_inventory_page(self.PAYLOAD, "76561198000000001")
        self.assertEqual(cursor, "222")
        self.assertTrue(more)

    def test_no_more_items_no_cursor(self):
        payload = dict(self.PAYLOAD, more_items=0)
        _, cursor, more = parse_inventory_page(payload, "76561198000000001")
        self.assertIsNone(cursor)
        self.assertFalse(more)

    def test_empty_payload(self):
        items, cursor, more = parse_inventory_page({}, "76561198000000001")
        self.assertEqual(items, [])
        self.assertFalse(more)


class ProfileParseTests(unittest.TestCase):
    def test_matching_player(self):
        payload = {"response": {"players": [{"steamid": "76561198000000001", "personaname": "Test",
                                             "avatarfull": "https://a/x.jpg", "profileurl": "https://steamcommunity.com/id/t/",
                                             "communityvisibilitystate": 3}]}}
        p = parse_player_summary(payload, "76561198000000001")
        self.assertEqual(p.persona_name, "Test")
        self.assertEqual(p.visibility_state, 3)

    def test_no_match_returns_none(self):
        self.assertIsNone(parse_player_summary({"response": {"players": []}}, "76561198000000001"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
