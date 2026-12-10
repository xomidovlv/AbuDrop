import pytest

from app.services.prices import (
    _parse_cbu_usd,
    _parse_skinport_items,
    _parse_usd_price,
    build_market_hash_name,
    lookup_price,
)


def test_skinport_official_response_shape_is_parsed():
    items = [
        {
            "market_hash_name": "AK-47 | Aquamarine Revenge (Battle-Scarred)",
            "currency": "USD",
            "min_price": 22.0,
            "median_price": 34.62,
            "quantity": 15,
        },
        {
            "market_hash_name": "★ Talon Knife | Doppler (Minimal Wear)",
            "currency": "USD",
            "min_price": None,
            "median_price": None,
            "quantity": 0,
        },
    ]
    assert _parse_skinport_items(items) == {
        "AK-47 | Aquamarine Revenge (Battle-Scarred)": 22.0
    }


def test_cbu_official_response_shape_is_parsed():
    items = [
        {"Ccy": "EUR", "Nominal": "1", "Rate": "13177.17"},
        {"Ccy": "USD", "Nominal": "1", "Rate": "12121.40"},
    ]
    assert _parse_cbu_usd(items) == 12121.40


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("$27.71", 27.71),
        ("USD 27.71", 27.71),
        ("26.60", 26.60),
        ("N/A", None),
    ],
)
def test_steam_price_response_is_parsed(raw, expected):
    assert _parse_usd_price(raw) == expected


def test_market_hash_name_matching_is_exact_then_variant():
    prices = {
        "AK-47 | Redline (Field-Tested)": 12.34,
        "StatTrak™ AK-47 | Redline (Field-Tested)": 20.50,
    }
    assert lookup_price(prices, "AK-47 | Redline (Field-Tested)") == 12.34
    assert lookup_price(
        prices,
        "AK-47 | Redline (Field-Tested)",
        stattrak=True,
    ) == 20.50
    assert build_market_hash_name("MP9 | Sand Dashed (Minimal Wear)", stattrak=True).startswith("StatTrak™ ")
    assert lookup_price(prices, "Not Real | Skin (Well-Worn)") is None
