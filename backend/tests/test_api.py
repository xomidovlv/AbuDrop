"""API tests (need: pip install -r requirements.txt, PostgreSQL via DATABASE_URL).
Run: pytest -q"""
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/api/health").json() == {"status": "ok"}


def test_list_has_source_and_pagination():
    r = client.get("/api/skins", params={"page": 1, "page_size": 2})
    assert r.status_code == 200
    body = r.json()
    assert {"items", "total", "page", "page_size", "pages", "source"} <= body.keys()
    assert body["source"]["prices_available"] in (True, False)
    assert len(body["items"]) <= 2


def test_page_size_capped():
    assert client.get("/api/skins", params={"page_size": 500}).status_code == 422


def test_bad_sort_rejected():
    assert client.get("/api/skins", params={"sort": "price_asc"}).status_code == 422


def test_search_requires_two_chars():
    assert client.get("/api/skins/search", params={"q": "a"}).status_code == 422


def test_categories_shape():
    body = client.get("/api/skins/categories").json()
    assert {"categories", "weapons", "wears", "rarities", "source"} <= body.keys()


def test_unknown_skin_404():
    assert client.get("/api/skins/999999999").status_code == 404


def test_demo_rows_are_labelled_when_served():
    body = client.get("/api/skins", params={"page_size": 100}).json()
    for item in body["items"]:
        if item["provider"] == "demo":
            assert item["is_demo"] is True
            assert item["name"].startswith("DEMO")
