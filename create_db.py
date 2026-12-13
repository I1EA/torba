"""Build data/pesticides.db, including Arabic and French columns.

Running this file replaces the database, then applies update_translations_fixed.sql.
Importing it does nothing.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from torba.paths import DB_PATH, TRANSLATIONS_SQL


def build_database(
    db_path: Path | None = None,
    translations_path: Path | None = None,
) -> int:
    """Create the pesticide table and return the number of translated rows."""
    destination = Path(db_path) if db_path is not None else DB_PATH
    sql_path = Path(translations_path) if translations_path is not None else TRANSLATIONS_SQL
    destination.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(destination)
    cursor = conn.cursor()

    # Drop existing table if it exists
    cursor.execute("DROP TABLE IF EXISTS pesticides")

    # Create table with clean structure
    cursor.execute("""
    CREATE TABLE pesticides (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        brand_names TEXT,
        common_names TEXT,
        risk TEXT,
        effects TEXT,
        alternative TEXT,
        safety_tip TEXT,
        banned_in_ma TEXT,
        h_codes TEXT,
        p_codes TEXT,
        use_cases TEXT,
        effects_ar TEXT,
        safety_tip_ar TEXT,
        alternative_ar TEXT,
        use_cases_ar TEXT,
        effects_fr TEXT,
        safety_tip_fr TEXT,
        alternative_fr TEXT,
        use_cases_fr TEXT
    )
    """)

    # Insert data directly 
    pesticides_data = [
        ("chlorpyrifos", "Dursban, Lorsban", "chlorpyrifos", "HIGH", 
         "Neurotoxin banned in EU", "Biological control, neem oil", 
         "Wear gloves and mask. Avoid spraying on windy days.", "YES", 
         "H301,H312,H410", "P280,P264,P301+P310,P391,P501", 
         "Citrus, olives, tomatoes, potatoes"),
        
        ("glyphosate", "Roundup, Ranger", "glyphosate", "MEDIUM", 
         "Possible carcinogen", "Manual weeding, cover crops", 
         "Use protective clothing. Wash hands after use.", "NO", 
         "H318,H411,H351", "P280,P305+P351+P338,P362,P501", 
         "Cereals, orchards, vineyards"),
        
        ("malathion", "Cythion, Maltox", "malathion", "MEDIUM", 
         "Skin irritation", "Natural predators, insecticidal soap", 
         "Avoid contact with skin. Shower after spraying.", "NO", 
         "H315,H319,H400", "P280,P302+P352,P305+P351+P338,P362,P501", 
         "Fruits, vegetables, ornamentals"),
        
        ("atrazine", "Aatrex, Atranex", "atrazine", "MEDIUM", 
         "Endocrine disruptor", "Crop rotation, mulching", 
         "Keep away from water sources.", "NO", 
         "H351,H373,H410", "P260,P308+P313,P391,P501", 
         "Maize, sorghum, sugar cane"),
        
        ("paraquat", "Gramoxone, Parazone", "paraquat", "HIGH", 
         "Highly toxic banned globally", "Mechanical weeding, organic mulch", 
         "DANGEROUS. Use extreme caution. Avoid at all costs.", "YES", 
         "H300,H311,H315,H319,H330,H410", "P260,P264,P280,P301+P310,P302+P352,P304+P340,P501", 
         "Cotton, potatoes, tomatoes"),
        
        ("cypermethrin", "Cymbush, Cyperkill", "cypermethrin", "MEDIUM", 
         "Skin and eye irritation", "Biological control, pheromone traps", 
         "Wear goggles and gloves. Wash skin immediately.", "NO", 
         "H302,H315,H317,H319,H410", "P280,P261,P302+P352,P305+P351+P338,P333+P313,P501", 
         "Cotton, fruits, vegetables"),
        
        ("deltamethrin", "Decis, K-Othrine", "deltamethrin", "MEDIUM", 
         "Neurotoxin", "Natural predators, neem-based sprays", 
         "Avoid inhalation. Use in well-ventilated areas.", "NO", 
         "H301,H331,H315,H317,H410", "P261,P264,P270,P280,P301+P310,P304+P340,P501", 
         "Cereals, fruits, vegetables"),
        
        ("mancozeb", "Dithane, Manzate", "mancozeb", "HIGH", 
         "Carcinogen banned in EU", "Sulfur-based fungicides, copper sprays", 
         "Avoid prolonged exposure. Use respirator.", "YES", 
         "H317,H318,H351,H373,H410", "P280,P261,P272,P302+P352,P305+P351+P338,P333+P313,P501", 
         "Potatoes, tomatoes, vines, fruit trees"),
        
        ("carbendazim", "Bavistin, Derosal", "carbendazim", "HIGH", 
         "Reproductive toxin", "Biological fungicides, compost tea", 
         "Do not use near pregnant women or children.", "NO", 
         "H340,H360,H351,H373,H410", "P201,P202,P280,P308+P313,P405,P501", 
         "Cereals, fruits, vegetables"),
        
        ("imidacloprid", "Admire, Confidor", "imidacloprid", "HIGH", 
         "Bee killer banned in EU", "Natural insect repellents, companion planting", 
         "Avoid spraying during flowering periods.", "NO", 
         "H301,H315,H319,H335,H410", "P261,P264,P270,P280,P301+P310,P305+P351+P338,P501", 
         "Potatoes, vegetables, fruits, cereals"),
        
        ("dimethoate", "Rogor, Cygon", "dimethoate", "HIGH", 
         "Neurotoxin banned in EU", "Biological control", 
         "Use protective equipment.", "NO", 
         "H301,H312,H315,H319,H330,H410", "P260,P264,P280,P301+P310,P302+P352,P304+P340,P501", 
         "Fruits, vegetables, cereals"),
        
        ("fenitrothion", "Sumithion, Fenitox", "fenitrothion", "HIGH", 
         "Neurotoxin banned in EU", "Biological control", 
         "Handle with extreme care.", "NO", 
         "H301,H311,H315,H319,H330,H410", "P260,P264,P280,P301+P310,P304+P340,P305+P351+P338,P501", 
         "Cereals, rice, fruits, vegetables"),
        
        ("methomyl", "Lannate, Nudrin", "methomyl", "HIGH", 
         "Highly toxic banned in EU", "Biological alternatives", 
         "Avoid contact.", "NO", 
         "H301,H311,H315,H319,H330,H410", "P260,P264,P280,P301+P310,P304+P340,P305+P351+P338,P501", 
         "Various crops"),
        
        ("endosulfan", "Thiodan, Phaser", "endosulfan", "HIGH", 
         "Persistent organic pollutant banned globally", "Biological alternatives", 
         "Do not use.", "NO", 
         "H301,H311,H315,H319,H330,H410", "P260,P264,P280,P301+P310,P304+P340,P305+P351+P338,P501", 
         "Various crops"),
        
        ("diuron", "Karmex, Diurex", "diuron", "MEDIUM", 
         "Harmful to aquatic life", "Mechanical weeding", 
         "Keep away from water.", "NO", 
         "H302,H373,H410", "P260,P264,P270,P280,P301+P312,P501", 
         "Various crops"),
        
        ("linuron", "Afalon, Linurex", "linuron", "MEDIUM", 
         "Harmful to aquatic life", "Crop rotation", 
         "Avoid runoff.", "NO", 
         "H302,H373,H410", "P260,P264,P270,P280,P301+P312,P501", 
         "Various crops"),
        
        ("prometryn", "Gesagard, Promet", "prometryn", "MEDIUM", 
         "Endocrine disruptor", "Crop rotation", 
         "Use with caution.", "NO", 
         "H351,H373,H410", "P260,P308+P313,P391,P501", 
         "Various crops"),
        
        ("terbuthylazine", "Gardoprim, Terbuthyl", "terbuthylazine", "MEDIUM", 
         "Endocrine disruptor", "Crop rotation, mulch", 
         "Protect water sources.", "NO", 
         "H351,H373,H410", "P260,P308+P313,P391,P501", 
         "Various crops"),
        
        ("bromoxynil", "Buctril, Bromox", "bromoxynil", "LOW", 
         "Minor irritation", "Manual control", 
         "Use gloves.", "NO", 
         "H302,H315,H319,H410", "P264,P270,P280,P301+P312,P305+P351+P338,P501", 
         "Various crops"),
        
        ("ioxynil", "Actril, Ioxyn", "ioxynil", "LOW", 
         "Minor irritation", "Manual control", 
         "Use gloves.", "NO", 
         "H302,H315,H319,H410", "P264,P270,P280,P301+P312,P305+P351+P338,P501", 
         "Various crops"),
        
        ("oxyfluorfen", "Goal, Galigan", "oxyfluorfen", "LOW", 
         "Minor irritation", "Mechanical control", 
         "Use goggles.", "NO", 
         "H315,H319,H410", "P264,P280,P305+P351+P338,P501", 
         "Various crops"),
        
        ("pendimethalin", "Stomp, Pendi", "pendimethalin", "LOW", 
         "Minor irritation", "Mechanical control", 
         "Cover soil after use.", "NO", 
         "H315,H319,H410", "P264,P280,P305+P351+P338,P501", 
         "Various crops"),
        
        ("trifluralin", "Treflan, Triflur", "trifluralin", "LOW", 
         "Minor irritation", "Mechanical control", 
         "Use gloves and mask.", "NO", 
         "H315,H319,H410", "P264,P280,P305+P351+P338,P501", 
         "Various crops")
    ]

    # Insert all data
    cursor.executemany("""
    INSERT INTO pesticides (
        name, brand_names, common_names, risk, effects, 
        alternative, safety_tip, banned_in_ma, h_codes, p_codes, use_cases
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, pesticides_data)

    conn.commit()
    if sql_path.is_file():
        cursor.executescript(sql_path.read_text(encoding="utf-8"))
        conn.commit()
    translated = cursor.execute(
        "SELECT COUNT(*) FROM pesticides WHERE effects_ar IS NOT NULL AND effects_fr IS NOT NULL"
    ).fetchone()[0]
    conn.close()
    return int(translated)


if __name__ == "__main__":
    count = build_database()
    print(f"Database created successfully with translated notes for {count} pesticides.")
    print(f"File: {DB_PATH}")
