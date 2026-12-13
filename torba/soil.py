"""Soil-colour guide based on the bundled INRA table."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from torba.paths import SOIL_PATH
from torba.textutil import clean_text

_HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
_REQUIRED = {"color_name", "hex_code", "organic_matter_percent", "recommendation"}


@dataclass(frozen=True)
class SoilColor:
    """One row of the soil colour guide."""

    name: str
    hex_code: str | None
    organic_matter: str
    recommendation: str


def _organic_matter(value: object) -> str:
    if value is None:
        return ""
    try:
        if pd.isna(value):
            return ""
    except TypeError:
        pass
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def load_soil_colors(path: Path | None = None) -> dict[str, SoilColor]:
    """Load soil colours. A missing or broken file returns an empty guide."""
    csv_path = Path(path) if path is not None else SOIL_PATH
    if not csv_path.is_file():
        return {}
    try:
        frame = pd.read_csv(csv_path)
    except (OSError, UnicodeError, ValueError, pd.errors.ParserError):
        return {}
    if not _REQUIRED.issubset(frame.columns):
        return {}
    colors: dict[str, SoilColor] = {}
    for record in frame.to_dict(orient="records"):
        name = clean_text(record.get("color_name"))
        if not name:
            continue
        raw_hex = clean_text(record.get("hex_code")) or ""
        colors[name] = SoilColor(
            name=name,
            hex_code=raw_hex if _HEX.fullmatch(raw_hex) else None,
            organic_matter=_organic_matter(record.get("organic_matter_percent")),
            recommendation=clean_text(record.get("recommendation")) or "",
        )
    return colors
