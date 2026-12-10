"""ByMykel CSGO-API provider. Catalog data only: no live marketplace prices."""
import json
import logging
from pathlib import Path
from typing import Any

import httpx

log = logging.getLogger(__name__)

ALLOWED_DATASETS = {"skins", "skins_not_grouped", "all"}


class ByMykelProvider:
    name = "bymykel"

    def __init__(
        self,
        base_url: str = "https://raw.githubusercontent.com/ByMykel/CSGO-API/main/public/api",
        language: str = "en",
        cache_dir: Path | None = None,
        timeout: float = 30.0,
        client: httpx.AsyncClient | None = None,
    ):
        self.base = f"{base_url.rstrip('/')}/{language}"
        self.cache_dir = cache_dir
        self._client = client or httpx.AsyncClient(timeout=timeout, follow_redirects=True)

    async def fetch_dataset(self, dataset: str) -> list[dict[str, Any]]:
        if dataset not in ALLOWED_DATASETS:
            raise ValueError(f"Unsupported dataset: {dataset}")
        try:
            resp = await self._client.get(f"{self.base}/{dataset}.json")
            resp.raise_for_status()
            data = resp.json()
        except (httpx.HTTPError, json.JSONDecodeError) as exc:
            log.warning("ByMykel fetch failed for %s: %s", dataset, exc)
            cached = self._read_cache(dataset)
            if cached is None:
                raise
            log.info("Using cached %s after fetch failure", dataset)
            return cached
        if isinstance(data, dict):  # all.json is keyed by id; normalize to a list
            data = list(data.values())
        if not isinstance(data, list):
            raise ValueError(f"{dataset}: expected a JSON array, got {type(data).__name__}")
        self._write_cache(dataset, data)
        return data

    def _cache_path(self, dataset: str) -> Path | None:
        return self.cache_dir / f"{dataset}.json" if self.cache_dir else None

    def _write_cache(self, dataset: str, data: list) -> None:
        path = self._cache_path(dataset)
        if path:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(data), encoding="utf-8")

    def _read_cache(self, dataset: str) -> list | None:
        path = self._cache_path(dataset)
        if path and path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        return None

    async def aclose(self) -> None:
        await self._client.aclose()
