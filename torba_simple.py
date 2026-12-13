"""Command-line pesticide lookup.

Uses the same database and translations as the Streamlit app.

    python torba_simple.py
"""

from __future__ import annotations

from torba.db import DatabaseNotFoundError, DatabaseReadError, load_catalog, search_pesticide
from torba.i18n import LANG_TEXT
from torba.search import suggest_pesticide

_CLI = {
    "1": ("English", ""),
    "2": ("العربية", "_ar"),
    "3": ("Français", "_fr"),
}


def main() -> None:
    print("\nSelect language:")
    print("1. English")
    print("2. العربية (Arabic)")
    print("3. Français (French)")
    try:
        lang_choice = input("Enter 1, 2, or 3: ")
    except EOFError:
        print()
        return
    language, suffix = _CLI.get(lang_choice.strip(), _CLI["1"])
    text = LANG_TEXT[language]
    try:
        pesticide = input(str(text["search_placeholder"]) + " ")
    except EOFError:
        print()
        return
    try:
        result = search_pesticide(pesticide)
        if result is None:
            names, brands = load_catalog()
            suggestion = suggest_pesticide(pesticide, names, brands)
            if suggestion:
                print(f"Did you mean {suggestion}?")
                result = search_pesticide(suggestion)
    except DatabaseNotFoundError:
        print("Database not found. Run: python create_db.py")
        return
    except DatabaseReadError:
        print("Could not read the pesticide database.")
        return
    if result is None:
        print(str(text["not_found"]))
        return
    print(f"\n{'=' * 50}")
    print(f" {result.name.upper()}")
    print(f"{'=' * 50}")
    print(f"{text['risk']}: {result.risk_level}")
    print(f"{text['effects']}: {result.text('effects', suffix)}")
    print(f"{text['safety_tip']}: {result.text('safety_tip', suffix)}")
    print(f"{text['alternative']}: {result.text('alternative', suffix)}")
    print(f"{text['banned']}: {result.banned_in_ma}")
    print(f"{'=' * 50}\n")


if __name__ == "__main__":
    main()
