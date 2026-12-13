"""Soil colour loading rejects broken files and unsafe colour values."""

from __future__ import annotations

from pathlib import Path

from torba.soil import load_soil_colors


def test_bundled_soil_guide_has_four_colours() -> None:
    colors = load_soil_colors()
    assert set(colors) == {"Dark brown", "Brown", "Light brown", "Sandy yellow"}
    assert colors["Dark brown"].hex_code == "#4A3728"


def test_missing_file_is_an_empty_guide(tmp_path: Path) -> None:
    assert load_soil_colors(tmp_path / "missing.csv") == {}


def test_bad_hex_is_not_kept_for_html(tmp_path: Path) -> None:
    path = tmp_path / "soil.csv"
    path.write_text(
        "color_name,hex_code,organic_matter_percent,recommendation\n"
        'Red sand,red;}</style>,1.0,"Add compost"\n',
        encoding="utf-8",
    )
    color = load_soil_colors(path)["Red sand"]
    assert color.hex_code is None
    assert color.recommendation == "Add compost"


def test_missing_columns_are_ignored(tmp_path: Path) -> None:
    path = tmp_path / "soil.csv"
    path.write_text("color_name,hex_code\nBrown,#000000\n", encoding="utf-8")
    assert load_soil_colors(path) == {}
