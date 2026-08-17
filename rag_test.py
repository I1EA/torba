import sqlite3
import ollama

# Connect to your pesticide database
conn = sqlite3.connect("data/pesticides.db")
cursor = conn.cursor()

# Ask the user for a pesticide name
pesticide = input("Enter pesticide name: ")

# Search the database
cursor.execute("SELECT name, risk, effects, safety_tip, alternative, banned_in_ma FROM pesticides WHERE name = ? OR brand_names LIKE ?", (pesticide, f"%{pesticide}%"))
result = cursor.fetchone()

if result:
    name, risk, effects, safety_tip, alternative, banned = result
    context = f"""
Pesticide: {name}
Risk Level: {risk}
Health Effects: {effects}
Safety Tip: {safety_tip}
Safer Alternative: {alternative}
Banned in Morocco: {banned}
"""
    print(f"\nDatabase says:\n{context}")

    # Use TinyLlama to format it conversationally
    print("\nAI-formatted answer:")
    prompt = f"Using this information, answer clearly and simply for a farmer. Reply in English only, never in German or any other language.\n\n{context}\n\nFarmer's question: What are the risks of using {name}?"
    response = ollama.chat(model='tinyllama', messages=[{'role': 'user', 'content': prompt}])
    print(response['message']['content'])
else:
    print(f"'{pesticide}' not found in database.")
import sqlite3
import ollama

# Connect to your pesticide database
conn = sqlite3.connect("data/pesticides.db")
cursor = conn.cursor()

# Ask the user for a pesticide name
pesticide = input("Enter pesticide name: ")

# Search the database
cursor.execute("SELECT name, risk, effects, safety_tip, alternative, banned_in_ma FROM pesticides WHERE name = ? OR brand_names LIKE ?", (pesticide, f"%{pesticide}%"))
result = cursor.fetchone()

if result:
    name, risk, effects, safety_tip, alternative, banned = result
    context = f"""
Pesticide: {name}
Risk Level: {risk}
Health Effects: {effects}
Safety Tip: {safety_tip}
Safer Alternative: {alternative}
Banned in Morocco: {banned}
"""
    print(f"\nDatabase says:\n{context}")

    # Use TinyLlama to format it conversationally
    print("\nAI-formatted answer:")
    prompt = f"Using this information, answer clearly and simply for a farmer. Reply in English only, never in German or any other language.\n\n{context}\n\nFarmer's question: What are the risks of using {name}?"
    response = ollama.chat(model='tinyllama', messages=[{'role': 'user', 'content': prompt}])
    print(response['message']['content'])
else:
    print(f"'{pesticide}' not found in database.")
