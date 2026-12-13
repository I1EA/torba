"""Optional multilingual Ollama experiment. Not used by the Torba app."""

from __future__ import annotations

import sqlite3


def main() -> None:
    try:
        import ollama
    except ImportError:
        print("Optional dependency 'ollama' is not installed. The Torba app does not need it.")
        return

    print("\nSelect language:")
    print("1. English")
    print("2. Arabic (العربية)")
    print("3. French")
    try:
        lang_choice = input("Enter 1, 2, or 3: ")
    except EOFError:
        print()
        return
    if lang_choice == "2":
        lang_prompt = "Reply in Arabic only (العربية). Use simple Arabic for farmers."
        query_text = "ادخل اسم المبيد: "
    elif lang_choice == "3":
        lang_prompt = "Reply in French only. Use simple French for farmers."
        query_text = "Entrez le nom du pesticide: "
    else:
        lang_prompt = "Reply in English only. Use simple English for farmers."
        query_text = "Enter pesticide name: "
    try:
        pesticide = input(query_text)
    except EOFError:
        print()
        return

    conn = sqlite3.connect("data/pesticides.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT name, risk, effects, safety_tip, alternative, banned_in_ma
        FROM pesticides
        WHERE LOWER(name) = LOWER(?)
           OR LOWER(brand_names) LIKE ?
           OR LOWER(common_names) LIKE ?
        """,
        (pesticide, f"%{pesticide}%", f"%{pesticide}%"),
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
        f"You are a pesticide safety assistant for farmers. {lang_prompt}\n\n"
        "Use this verified information to answer the farmer's question. "
        "Be clear, simple, and helpful.\n\n"
        f"{context}\n\n"
        f'Farmer\'s question: "Is {name} dangerous? What should I know about it?"\n\n'
        "Your answer:"
    )
    try:
        response = ollama.chat(model="tinyllama", messages=[{"role": "user", "content": prompt}])
        print(response["message"]["content"])
    except Exception as exc:
        print(f"Error: {exc}")


if __name__ == "__main__":
    main()
