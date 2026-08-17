import sqlite3

lang_text = {
    "1": {
        "name": "English",
        "query": "Enter pesticide name: ",
        "risk": "Risk Level",
        "effects": "Health Effects",
        "safety": "Safety Tip",
        "alternative": "Safer Alternative",
        "banned": "Banned in Morocco",
        "not_found": "Not found in database.",
        "suffix": ""
    },
    "2": {
        "name": "العربية",
        "query": "ادخل اسم المبيد: ",
        "risk": "مستوى الخطر",
        "effects": "التأثيرات الصحية",
        "safety": "نصيحة السلامة",
        "alternative": "بديل أكثر أماناً",
        "banned": "محظور في المغرب",
        "not_found": "غير موجود في قاعدة البيانات.",
        "suffix": "_ar"
    },
    "3": {
        "name": "Français",
        "query": "Entrez le nom du pesticide: ",
        "risk": "Niveau de risque",
        "effects": "Effets sur la santé",
        "safety": "Conseil de sécurité",
        "alternative": "Alternative plus sûre",
        "banned": "Interdit au Maroc",
        "not_found": "Non trouvé dans la base de données.",
        "suffix": "_fr"
    }
}

print("\n Select language:")
print("1. English")
print("2. العربية (Arabic)")
print("3. Français (French)")
lang_choice = input("Enter 1, 2, or 3: ")

lang = lang_text.get(lang_choice, lang_text["1"])
suffix = lang["suffix"]

# Connect to database
conn = sqlite3.connect("data/pesticides.db")
cursor = conn.cursor()

# Get pesticide name
pesticide = input(lang["query"])

# Build the query with dynamic column names based on language
if suffix:
    query = f"""
        SELECT name, risk, effects{suffix}, safety_tip{suffix}, alternative{suffix}, banned_in_ma
        FROM pesticides
        WHERE name = ? OR brand_names LIKE ? OR common_names LIKE ?
    """
else:
    query = """
        SELECT name, risk, effects, safety_tip, alternative, banned_in_ma
        FROM pesticides
        WHERE name = ? OR brand_names LIKE ? OR common_names LIKE ?
    """

cursor.execute(query, (pesticide, f"%{pesticide}%", f"%{pesticide}%"))
result = cursor.fetchone()

if result:
    name, risk, effects, safety_tip, alternative, banned = result

    # If no translation exists, fallback to English
    if suffix and effects is None:
        # Fallback to English columns
        cursor.execute("""
            SELECT name, risk, effects, safety_tip, alternative, banned_in_ma
            FROM pesticides
            WHERE name = ? OR brand_names LIKE ? OR common_names LIKE ?
        """, (pesticide, f"%{pesticide}%", f"%{pesticide}%"))
        result = cursor.fetchone()
        if result:
            name, risk, effects, safety_tip, alternative, banned = result

    print(f"\n{'='*50}")
    print(f" {name.upper()}")
    print(f"{'='*50}")
    print(f"{lang['risk']}: {risk}")
    print(f"{lang['effects']}: {effects}")
    print(f"{lang['safety']}: {safety_tip}")
    print(f"{lang['alternative']}: {alternative}")
    print(f"{lang['banned']}: {banned}")
    print(f"{'='*50}\n")
else:
    print(f" {lang['not_found']}")

conn.close()
