"""Typo-tolerant suggestions over pesticide names and brand names."""

from __future__ import annotations

from difflib import get_close_matches

from torba.textutil import normalize_query, query_status


def suggest_pesticide(
    query: object,
    names: list[str],
    brands: dict[str, str],
    *,
    cutoff: float = 0.5,
) -> str | None:
    """Return the canonical pesticide name closest to ``query``.

    Brand names are matched too, but the suggestion is always the pesticide
    they belong to (``lorsbann`` suggests ``chlorpyrifos``, not the brand).
    An exact name or brand returns None so the caller can show the record
    instead of a "did you mean" prompt.
    """
    if query_status(query) != "ok":
        return None
    cleaned = normalize_query(query).casefold()
    lookup: dict[str, str] = {}
    for name in names:
        lookup[name.casefold()] = name
    for brand, name in brands.items():
        lookup.setdefault(brand.casefold(), name)
    if cleaned in lookup:
        return None
    matches = get_close_matches(cleaned, list(lookup), n=1, cutoff=cutoff)
    if not matches:
        return None
    return lookup[matches[0]]
