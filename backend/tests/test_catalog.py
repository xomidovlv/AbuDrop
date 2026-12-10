"""Tests use SYNTHETIC fixtures. They verify parsing behavior, not real ByMykel data."""
import json
from pathlib import Path

import httpx
import pytest

from app.catalog.normalize import normalize_many, normalize_skin
from app.catalog.providers.bymykel import ByMykelProvider

FIX = Path(__file__).parent / "fixtures" / "skins_not_grouped.synthetic.json"


def load_fixture():
    return json.loads(FIX.read_text(encoding="utf-8"))


def test_valid_variants_are_kept_and_invalid_rejected():
    ok, rejected = normalize_many(load_fixture())
    assert [v.source_id for v in ok] == ["skin-SYNTHETIC_1_0", "skin-SYNTHETIC_1_1", "skin-SYNTHETIC_2_0"]
    reasons = dict(rejected)
    assert reasons[3] == "missing id"
    assert reasons[4] == "missing id"
    assert reasons[5].startswith("min_float > max_float")


def test_nulls_become_none_not_invented_values():
    res = normalize_skin(load_fixture()[2])
    assert res.skin.weapon is None and res.skin.wear is None
    assert res.skin.min_float is None and res.skin.image is None


def test_wear_and_variant_flags_parsed():
    fn, mw = (normalize_skin(r).skin for r in load_fixture()[:2])
    assert fn.wear == "Factory New" and mw.wear == "Minimal Wear"
    assert mw.stattrak is True and fn.stattrak is False
    assert fn.paint_index == "17"


def test_grouped_wears_list_is_kept_as_raw_wears():
    grouped = {"id": "skin-g", "name": "G", "wears": [{"name": "Factory New"}, {"name": "Field-Tested"}]}
    assert normalize_skin(grouped).skin.raw_wears == ["Factory New", "Field-Tested"]


def test_non_dict_record_rejected():
    assert normalize_skin("oops").skin is None


@pytest.mark.asyncio
async def test_provider_falls_back_to_cache_on_failure(tmp_path):
    cached = [{"id": "skin-c", "name": "Cached"}]
    (tmp_path / "skins_not_grouped.json").write_text(json.dumps(cached))

    def handler(request):
        return httpx.Response(503)

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    p = ByMykelProvider(cache_dir=tmp_path, client=client)
    assert await p.fetch_dataset("skins_not_grouped") == cached
    await p.aclose()


@pytest.mark.asyncio
async def test_provider_rejects_unknown_dataset():
    p = ByMykelProvider(client=httpx.AsyncClient())
    with pytest.raises(ValueError):
        await p.fetch_dataset("../secrets")
    await p.aclose()
