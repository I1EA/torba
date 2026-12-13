"""Lookup against the offline ONSSA homologation index.

The index is a CSV written by ``scripts/update_onssa.py``. Torba never treats
a hit as a legal certificate: the official attestation is the only document
that counts.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from difflib import get_close_matches
from pathlib import Path

from torba.paths import ONSSA_PATH
from torba.textutil import clean_text, fold, normalize_query, query_status

COLUMNS = (
    "product",
    "active_substance",
    "concentration",
    "formulation",
    "holder",
    "crop",
    "target",
    "dose",
    "dar",
    "applications",
    "homologation_number",
    "expiry",
    "fetched_at",
    "source_url",
)

SOURCE_URL = "https://eservice.onssa.gov.ma/IndPesticide.aspx"
_MAX_MATCHES = 60
_SUBSTANCE_SPLIT = ("+", "/", ";", ",")


class OnssaIndexError(ValueError):
    """Raised when the CSV exists but does not have the expected columns."""


@dataclass(frozen=True)
class OnssaUse:
    """One homologated use: a product on one crop, at one dose."""

    product: str
    active_substance: str
    concentration: str
    formulation: str
    holder: str
    crop: str
    target: str
    dose: str
    dar: str
    applications: str
    homologation_number: str
    expiry: str
    fetched_at: str = ""
    source_url: str = ""

    def as_dict(self) -> dict[str, str]:
        return {column: getattr(self, column) for column in COLUMNS}


@dataclass(frozen=True)
class OnssaLookup:
    """Homologation matches for one query."""

    matches: tuple[OnssaUse, ...]
    suggestion: str | None
    truncated: bool
    fetched_at: str
    source_url: str

    @property
    def product_count(self) -> int:
        return len({item.product.casefold() for item in self.matches if item.product})


def _cell(raw: dict[str, str | None], column: str) -> str:
    return clean_text(raw.get(column)) or ""


def use_from_mapping(raw: dict[str, str | None]) -> OnssaUse | None:
    """Build a use from a CSV row. Rows with no product and no substance are skipped."""
    use = OnssaUse(
        product=_cell(raw, "product"),
        active_substance=_cell(raw, "active_substance"),
        concentration=_cell(raw, "concentration"),
        formulation=_cell(raw, "formulation"),
        holder=_cell(raw, "holder"),
        crop=_cell(raw, "crop"),
        target=_cell(raw, "target"),
        dose=_cell(raw, "dose"),
        dar=_cell(raw, "dar"),
        applications=_cell(raw, "applications"),
        homologation_number=_cell(raw, "homologation_number"),
        expiry=_cell(raw, "expiry"),
        fetched_at=_cell(raw, "fetched_at"),
        source_url=_cell(raw, "source_url"),
    )
    if not use.product and not use.active_substance:
        return None
    return use


def load_index(path: Path | None = None) -> list[OnssaUse]:
    """Load the offline index. A missing file means the index was not fetched yet."""
    csv_path = Path(path) if path is not None else ONSSA_PATH
    if not csv_path.is_file():
        return []
    try:
        with csv_path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            fieldnames = set(reader.fieldnames or [])
            required = {"product", "active_substance", "crop", "dose", "dar"}
            if not required.issubset(fieldnames):
                raise OnssaIndexError(
                    f"{csv_path.name} is missing columns: {sorted(required - fieldnames)}"
                )
            uses: list[OnssaUse] = []
            for row in reader:
                use = use_from_mapping(row)
                if use is not None:
                    uses.append(use)
    except OSError as exc:
        raise OnssaIndexError(f"Could not read {csv_path.name}.") from exc
    except csv.Error as exc:
        raise OnssaIndexError(f"Could not parse {csv_path.name}.") from exc
    return uses


def _substance_keys(substance: str) -> set[str]:
    folded = fold(substance)
    keys = {folded} if folded else set()
    for separator in _SUBSTANCE_SPLIT:
        if separator in substance:
            for part in substance.split(separator):
                piece = fold(part)
                if piece:
                    keys.add(piece)
    return keys


def _content_key(use: OnssaUse) -> tuple[str, ...]:
    return tuple(getattr(use, column) for column in COLUMNS if column not in {"fetched_at", "source_url"})


def dedupe_uses(uses: list[OnssaUse]) -> list[OnssaUse]:
    """Drop repeated usage rows while keeping the first one."""
    seen: set[tuple[str, ...]] = set()
    unique: list[OnssaUse] = []
    for use in uses:
        key = _content_key(use)
        if key in seen:
            continue
        seen.add(key)
        unique.append(use)
    return unique


def lookup_onssa(uses: list[OnssaUse], query: object) -> OnssaLookup:
    """Match a product name or active substance. Crops alone do not match.

    Exact product names win over a substance search, which wins over a
    substring. When nothing matches, a close product name is returned as a
    suggestion and is not presented as a homologation.
    """
    fetched_at = next((item.fetched_at for item in uses if item.fetched_at), "")
    source_url = next((item.source_url for item in uses if item.source_url), SOURCE_URL)
    empty = OnssaLookup((), None, False, fetched_at, source_url)
    if query_status(query) != "ok" or not uses:
        return empty
    needle = fold(normalize_query(query))

    exact_products = [item for item in uses if fold(item.product) == needle]
    if exact_products:
        return _pack(exact_products, fetched_at, source_url)

    exact_substances = [item for item in uses if needle in _substance_keys(item.active_substance)]
    if exact_substances:
        return _pack(exact_substances, fetched_at, source_url)

    partial = [
        item
        for item in uses
        if needle in fold(item.product) or needle in fold(item.active_substance)
    ]
    if partial:
        return _pack(partial, fetched_at, source_url)

    names = sorted({item.product for item in uses if item.product})
    folded_names = {fold(name): name for name in names}
    matches = get_close_matches(needle, list(folded_names), n=1, cutoff=0.72)
    suggestion = folded_names[matches[0]] if matches else None
    return OnssaLookup((), suggestion, False, fetched_at, source_url)


def _pack(matches: list[OnssaUse], fetched_at: str, source_url: str) -> OnssaLookup:
    truncated = len(matches) > _MAX_MATCHES
    return OnssaLookup(tuple(matches[:_MAX_MATCHES]), None, truncated, fetched_at, source_url)
