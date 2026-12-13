"""Optional experiment: ask a local Ollama model to rephrase a database row.

This is not part of the Torba app. The app does not depend on Ollama.
"""

from __future__ import annotations

import sqlite3


def main() -> None:
    try:
        import ollama
    except ImportError:
        print("Optional dependency 'ollama' is not installed. The Torba app does not need it.")
        return

    conn = sqlite3.connect("data/pesticides.db")
    cursor = conn.cursor()
    try:
        pesticide = input("Enter pesticide name: ")
    except EOFError:
        print()
        return
    cursor.execute(
        """
        SELECT name, risk, effects, safety_tip, alternative, banned_in_ma
        FROM pesticides
        WHERE LOWER(name) = LOWER(?) OR LOWER(brand_names) LIKE ?
        """,
        (pesticide, f"%{pesticide}%"),
    )
    result = cursor.fetchone()
    conn.close()
    if not result:
        print(f"'{pesticide}' not found in database.")
        return
    name, risk, effects, safety_tip, alternative, banned = result
    context = (
        f"Pesticide: {name}\nRisk Level: {risk}\nHealth Effects: {effects}\n"
        f"Safety Tip: {safety_tip}\nSafer Alternative: {alternative}\n"
        f"Banned in Morocco: {banned}\n"
    )
    print(f"\nDatabase says:\n{context}")
    prompt = (
        "Using this information, answer clearly and simply for a farmer. "
        "Reply in English only.\n\n"
        f"{context}\n\nFarmer's question: What are the risks of using {name}?"
    )
    response = ollama.chat(model="tinyllama", messages=[{"role": "user", "content": prompt}])
    print(response["message"]["content"])


if __name__ == "__main__":
    main()
