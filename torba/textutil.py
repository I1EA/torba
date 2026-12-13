"""Small string helpers shared by search, reports, and the ONSSA index."""

from __future__ import annotations

import unicodedata

MIN_QUERY_LENGTH = 3
MAX_QUERY_LENGTH = 80

_EMPTY = frozenset({"", "nan", "none", "null"})


def clean_text(value: object) -> str | None:
    """Return a stripped string, or None for blanks and spreadsheet nulls."""
    if value is None:
        return None
    if isinstance(value, float) and value != value:
        return None
    text = str(value).strip()
    if text.casefold() in _EMPTY:
        return None
    return text


def fold(value: object) -> str:
    """Case-fold and strip accents so ``glyfosate`` can meet ``Glyphosate`` later.

    Arabic letters are left intact. This is only for comparison, not display.
    """
    text = clean_text(value) or ""
    decomposed = unicodedata.normalize("NFKD", text)
    without_marks = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(without_marks.casefold().split())


def normalize_query(query: object) -> str:
    """Collapse whitespace and cap length. Does not change case."""
    if query is None:
        return ""
    text = " ".join(str(query).split())
    return text[:MAX_QUERY_LENGTH]


def query_status(query: object) -> str:
    """Classify a search box value as ``empty``, ``short``, or ``ok``."""
    cleaned = normalize_query(query)
    if not cleaned:
        return "empty"
    if len(cleaned) < MIN_QUERY_LENGTH:
        return "short"
    return "ok"


def like_pattern(query: str) -> str:
    """Build a SQLite LIKE pattern that treats ``%`` and ``_`` as ordinary characters."""
    escaped = (
        query.casefold()
        .replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )
    return f"%{escaped}%"


def validate_report(product_name: object, chemical: object = None) -> str | None:
    """Return an error code when a missing-product report is not usable."""
    name = " ".join(str(product_name or "").split())
    ingredient = " ".join(str(chemical or "").split())
    if not name:
        return "name_required"
    if len(name) > 200:
        return "name_too_long"
    if len(ingredient) > 200:
        return "chemical_too_long"
    return None
