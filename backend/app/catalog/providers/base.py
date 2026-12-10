"""Provider interface. Pricing and marketplace providers implement the same shape later."""
from typing import Any, Protocol


class CatalogProvider(Protocol):
    name: str

    async def fetch_dataset(self, dataset: str) -> list[dict[str, Any]]:
        """Return the raw records for a dataset file, e.g. 'skins_not_grouped'."""
        ...
