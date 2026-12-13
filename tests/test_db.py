"""The bundled database keeps Arabic and French columns."""

from __future__ import annotations

from pathlib import Path

from create_db import build_database
from torba.db import search_pesticide


def test_shipped_database_keeps_translations() -> None:
    pesticide = search_pesticide("chlorpyrifos")
    assert pesticide is not None
    assert pesticide.risk_level == "HIGH"
    assert pesticide.is_banned
    french = pesticide.text("effects", "_fr")
    arabic = pesticide.text("effects", "_ar")
    assert french and "Neurotoxine" in french
    assert arabic and "سم عصبي" in arabic
    assert pesticide.text("effects", "") == pesticide.effects


def test_rebuilding_database_includes_translations(tmp_path: Path) -> None:
    destination = tmp_path / "pesticides.db"
    assert build_database(destination) == 23
    pesticide = search_pesticide("paraquat", destination)
    assert pesticide is not None
    assert pesticide.is_banned
    assert pesticide.text("safety_tip", "_ar")
