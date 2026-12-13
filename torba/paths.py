"""Filesystem locations for Torba's local data."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "pesticides.db"
SOIL_PATH = DATA_DIR / "soil_colors.csv"
ONSSA_PATH = DATA_DIR / "onssa_index.csv"
TRANSLATIONS_SQL = ROOT / "update_translations_fixed.sql"
