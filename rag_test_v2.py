import sqlite3
import ollama

# Connect to database
conn = sqlite3.connect("data/pesticides.db")
cursor = conn.cursor()

# Language selection
print("\n🌍 Select language:")
print("1. English")
print("2. Arabic (العربية)")
print("3. French")
lang_choice = input("Enter 1, 2, or 3: ")

if lang_choice == "2":
    lang_prompt = "Reply in Arabic only (العربية). Use simple Arabic for farmers."
    query_text = "ادخل اسم المبيد: "
elif lang_choice == "3":
    lang_prompt = "Reply in French only. Use simple French for farmers."
    query_text = "Entrez le nom du pesticide: "
else:
    lang_prompt = "Reply in English only. Use simple English for farmers."
    query_text = "Enter pesticide name: "

# Get pesticide name
pesticide = input(query_text)

# Search database
cursor.execute("""
    SELECT name, risk, effects, safety_tip, alternative, banned_in_ma 
    FROM pesticides 
    WHERE name = ? OR brand_names LIKE ? OR common_names LIKE ?
""", (pesticide, f"%{pesticide}%", f"%{pesticide}%"))
result = cursor.fetchone()

if result:
    name, risk, effects, safety_tip, alternative, banned = result
    
    # Build context
    context = f"""
Pesticide: {name}
Risk Level: {risk}
Health Effects: {effects}
Safety Tip: {safety_tip}
Safer Alternative: {alternative}
Banned in Morocco: {banned}
"""
    print(f"\n📋 Database says:\n{context}")
    
    # Build prompt with strong language instruction
    prompt = f"""You are a pesticide safety assistant for farmers. {lang_prompt}

IMPORTANT: NEVER use German. NEVER use the farmer's question language. ONLY use the language specified above.

Use this verified information to answer the farmer's question. Be clear, simple, and helpful.

{context}

Farmer's question: "Is {name} dangerous? What should I know about it?"

Your answer:"""

    print("\n🤖 AI response:\n")
    
    try:
        response = ollama.chat(
            model='tinyllama',
            messages=[{'role': 'user', 'content': prompt}]
        )
        print(response['message']['content'])
    except Exception as e:
        print(f"Error: {e}")
else:
    print(f"❌ '{pesticide}' not found in database.")

conn.close()
