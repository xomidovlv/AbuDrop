"""Parsing for Steam Community public CS2 inventory responses (stdlib only).

Field names used here follow the publicly documented Steam inventory JSON shape
(assets + descriptions). They have NOT been verified against a live response in
this build environment. Unknown or missing fields become None. Float values are not
present in this endpoint, so float is always None.
"""
from dataclasses import dataclass, field
from typing import Any

CS2_APP_ID = 730
CS2_CONTEXT_ID = "2"


@dataclass
class InventoryItem:
    asset_id: str
    class_id: str | None
    instance_id: str | None
    name: str | None
    market_hash_name: str | None
    amount: int
    weapon: str | None
    exterior: str | None
    rarity: str | None
    rarity_color: str | None
    icon_url: str | None
    inspect_link: str | None
    tradable: bool | None
    marketable: bool | None
    item_type: str | None
    name_color: str | None
    tags: list[str] = field(default_factory=list)


def _tag(tags: list[dict], category: str) -> str | None:
    for t in tags:
        if isinstance(t, dict) and t.get("category") == category:
            value = t.get("localized_tag_name") or t.get("internal_name")
            if isinstance(value, str) and value:
                return value
    return None


def _inspect_link(actions: list[Any], owner_steamid: str, asset_id: str) -> str | None:
    for action in actions or []:
        if isinstance(action, dict) and isinstance(action.get("link"), str):
            return (
                action["link"]
                .replace("%owner_steamid%", owner_steamid)
                .replace("%assetid%", asset_id)
            )
    return None


def _flag(value: Any) -> bool | None:
    """Steam sends flags as 1/0 integers or booleans; anything else is unknown."""
    if isinstance(value, bool):
        return value
    if isinstance(value, int) and value in (0, 1):
        return bool(value)
    return None


def _str(value: Any) -> str | None:
    return value if isinstance(value, str) and value else None


def parse_inventory_page(payload: dict, owner_steamid: str) -> tuple[list[InventoryItem], str | None, bool]:
    """Returns (items, last_assetid for the next page or None, more_items)."""
    if not isinstance(payload, dict):
        raise ValueError("inventory payload is not an object")
    assets = payload.get("assets") or []
    descriptions = payload.get("descriptions") or []
    desc_index: dict[tuple[str, str], dict] = {}
    for d in descriptions:
        if isinstance(d, dict):
            desc_index[(str(d.get("classid")), str(d.get("instanceid", "0")))] = d

    items: list[InventoryItem] = []
    for a in assets:
        if not isinstance(a, dict):
            continue
        asset_id = str(a["assetid"]) if a.get("assetid") is not None else None
        if not asset_id:
            continue
        class_id = str(a.get("classid")) if a.get("classid") is not None else None
        instance_id = str(a.get("instanceid", "0")) if a.get("instanceid") is not None else None
        d = desc_index.get((class_id or "", instance_id or "0"), {})
        tags = [t for t in (d.get("tags") or []) if isinstance(t, dict)]
        try:
            amount = max(1, int(a.get("amount", 1)))
        except (TypeError, ValueError):
            amount = 1
        rarity_tag = next((t for t in tags if t.get("category") == "Rarity"), None)
        items.append(
            InventoryItem(
                asset_id=asset_id,
                class_id=class_id,
                instance_id=instance_id,
                name=_str(d.get("name")),
                market_hash_name=_str(d.get("market_hash_name")),
                amount=amount,
                weapon=_tag(tags, "Weapon"),
                exterior=_tag(tags, "Exterior"),
                rarity=_str(rarity_tag.get("localized_tag_name")) if rarity_tag else None,
                rarity_color=_str(rarity_tag.get("color")) if rarity_tag else None,
                icon_url=_str(d.get("icon_url")),
                inspect_link=_inspect_link(d.get("actions"), owner_steamid, asset_id),
                tradable=_flag(d.get("tradable")),
                marketable=_flag(d.get("marketable")),
                item_type=_str(d.get("type")),
                name_color=_str(d.get("name_color")),
                tags=[v for v in (_str(t.get("localized_tag_name")) for t in tags) if v],
            )
        )

    more = bool(payload.get("more_items"))
    last = payload.get("more_start")
    if last is None:
        last = payload.get("last_assetid")
    next_cursor = str(last) if more and last is not None else None
    return items, next_cursor, more
