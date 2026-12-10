"""Tolerant parser for ByMykel skin records.

Only fields documented in the ByMykel CSGO-API README/docs are read. Anything
missing or null becomes None. Records without a usable id or name are rejected
with a reason instead of being inserted.
"""
from dataclasses import dataclass, field
from typing import Any

WEAR_NAMES = {
    "Factory New", "Minimal Wear", "Field-Tested", "Well-Worn", "Battle-Scarred",
}


@dataclass
class SkinVariant:
    source_id: str
    name: str
    weapon: str | None
    category: str | None
    pattern: str | None
    wear: str | None
    stattrak: bool
    souvenir: bool
    rarity: str | None
    rarity_color: str | None
    paint_index: str | None
    min_float: float | None
    max_float: float | None
    image: str | None
    description: str | None
    raw_wears: list[str] = field(default_factory=list)


@dataclass
class ParseResult:
    skin: SkinVariant | None
    rejected_reason: str | None = None


def _name_of(value: Any) -> str | None:
    """Accepts {'id','name'} objects or plain strings."""
    if isinstance(value, dict):
        v = value.get("name")
        return v if isinstance(v, str) and v.strip() else None
    if isinstance(value, str) and value.strip():
        return value
    return None


def _float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _str_or_none(value: Any) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


def normalize_skin(raw: dict[str, Any]) -> ParseResult:
    if not isinstance(raw, dict):
        return ParseResult(None, "record is not an object")

    source_id = _str_or_none(raw.get("id"))
    name = _str_or_none(raw.get("name"))
    if not source_id:
        return ParseResult(None, "missing id")
    if not name:
        return ParseResult(None, f"missing name for {source_id}")

    # Ungrouped records carry a single 'wear' object; grouped records carry 'wears' (list).
    wear = _name_of(raw.get("wear"))
    raw_wears: list[str] = []
    if isinstance(raw.get("wears"), list):
        raw_wears = [w for w in (_name_of(x) for x in raw["wears"]) if w]

    rarity_obj = raw.get("rarity")
    rarity = _name_of(rarity_obj)
    rarity_color = rarity_obj.get("color") if isinstance(rarity_obj, dict) else None

    min_f, max_f = _float(raw.get("min_float")), _float(raw.get("max_float"))
    if min_f is not None and max_f is not None and min_f > max_f:
        return ParseResult(None, f"min_float > max_float for {source_id}")

    return ParseResult(
        SkinVariant(
            source_id=source_id,
            name=name,
            weapon=_name_of(raw.get("weapon")),
            category=_name_of(raw.get("category")),
            pattern=_name_of(raw.get("pattern")),
            wear=wear,
            stattrak=raw.get("stattrak") is True,
            souvenir=raw.get("souvenir") is True,
            rarity=rarity,
            rarity_color=_str_or_none(rarity_color),
            paint_index=_str_or_none(str(raw["paint_index"])) if raw.get("paint_index") is not None else None,
            min_float=min_f,
            max_float=max_f,
            image=_str_or_none(raw.get("image")),
            description=_str_or_none(raw.get("description")),
            raw_wears=raw_wears,
        )
    )


def normalize_many(records: list[dict[str, Any]]) -> tuple[list[SkinVariant], list[tuple[int, str]]]:
    """Returns (valid variants, [(index, rejection reason)])."""
    ok: list[SkinVariant] = []
    rejected: list[tuple[int, str]] = []
    for i, rec in enumerate(records):
        res = normalize_skin(rec)
        if res.skin:
            ok.append(res.skin)
        else:
            rejected.append((i, res.rejected_reason or "unknown"))
    return ok, rejected
