"""SQLite access for the curated pesticide safety notes."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from torba.models import Pesticide
from torba.paths import DB_PATH
from torba.textutil import clean_text, like_pattern, normalize_query, query_status

_BASE_FIELDS = (
    "name",
    "brand_names",
    "common_names",
    "risk",
    "effects",
    "alternative",
    "safety_tip",
    "banned_in_ma",
    "h_codes",
    "p_codes",
    "use_cases",
)


class DatabaseNotFoundError(FileNotFoundError):
    """Raised when ``data/pesticides.db`` is missing."""


class DatabaseReadError(sqlite3.DatabaseError):
    """Raised when the pesticide file exists but cannot be read."""


def connect(db_path: Path | None = None) -> sqlite3.Connection:
    """Open the pesticide database, raising a clear error if it is missing."""
    path = Path(db_path) if db_path is not None else DB_PATH
    if not path.is_file():
        raise DatabaseNotFoundError(path)
    try:
        connection = sqlite3.connect(path)
    except sqlite3.Error as exc:
        raise DatabaseReadError(str(path)) from exc
    connection.row_factory = sqlite3.Row
    return connection


@contextmanager
def open_db(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    """Open the database and always close it. ``sqlite3`` does not close on exit."""
    connection = connect(db_path)
    try:
        yield connection
    finally:
        connection.close()


def pesticide_from_row(row: sqlite3.Row) -> Pesticide:
    """Map a database row, including any ``_ar`` / ``_fr`` columns that exist.

    The Streamlit app used to zip each row onto a fixed English column list.
    Translation columns sit after ``use_cases`` in the real database, so that
    zip dropped them and Arabic and French searches stayed in English.
    """
    keys = set(row.keys())
    values = {name: clean_text(row[name]) if name in keys else None for name in _BASE_FIELDS}
    translations = {
        key: text
        for key in keys
        if key.endswith(("_ar", "_fr")) and (text := clean_text(row[key]))
    }
    raw_id = row["id"] if "id" in keys else 0
    try:
        pesticide_id = int(raw_id)
    except (TypeError, ValueError):
        pesticide_id = 0
    if not values["name"]:
        values["name"] = ""
    return Pesticide(id=pesticide_id, translations=translations, **values)


def search_pesticide(query: object, db_path: Path | None = None) -> Pesticide | None:
    """Find one pesticide by name, brand, or common name.

    Blank queries and one- or two-character queries return None. LIKE
    wildcards in the query are matched literally, so ``%`` does not return
    the whole table.
    """
    if query_status(query) != "ok":
        return None
    cleaned = normalize_query(query)
    pattern = like_pattern(cleaned)
    sql_brand = """
        SELECT * FROM pesticides
        WHERE LOWER(brand_names) LIKE ? ESCAPE '\\'
           OR LOWER(common_names) LIKE ? ESCAPE '\\'
        LIMIT 1
    """
    try:
        with open_db(db_path) as connection:
            exact = connection.execute(
                "SELECT * FROM pesticides WHERE LOWER(name) = LOWER(?)",
                (cleaned,),
            ).fetchone()
            if exact is not None:
                return pesticide_from_row(exact)
            fuzzy = connection.execute(sql_brand, (pattern, pattern)).fetchone()
            if fuzzy is not None:
                return pesticide_from_row(fuzzy)
    except sqlite3.Error as exc:
        raise DatabaseReadError("Could not search the pesticide database.") from exc
    return None


def load_catalog(db_path: Path | None = None) -> tuple[list[str], dict[str, str]]:
    """Return pesticide names and a map of lower-case brand to pesticide name."""
    names: list[str] = []
    brands: dict[str, str] = {}
    try:
        with open_db(db_path) as connection:
            rows = connection.execute("SELECT name, brand_names FROM pesticides").fetchall()
    except sqlite3.Error as exc:
        raise DatabaseReadError("Could not read pesticide names.") from exc
    for row in rows:
        name = clean_text(row["name"])
        if not name:
            continue
        names.append(name)
        for piece in (row["brand_names"] or "").split(","):
            brand = piece.strip()
            if brand:
                brands.setdefault(brand.casefold(), name)
    return names, brands
