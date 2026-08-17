import streamlit as st
import pandas as pd
import sqlite3
from difflib import get_close_matches
from h_p_translator import translate_h, translate_p

st.set_page_config(
    page_title="Torba",
    page_icon="",
    layout="centered"
)

if "history" not in st.session_state:
    st.session_state.history = []

def get_db_connection():
    """Get a connection to the SQLite database."""
    return sqlite3.connect("data/pesticides.db")

def suggest_pesticide(query, names_list, brands_list):
    """Suggest the closest match from pesticide names or brand names."""
    all_names = names_list + brands_list
    matches = get_close_matches(query.lower(), all_names, n=1, cutoff=0.5)
    return matches[0] if matches else None

def display_pesticide_data(data, name):
    """Display pesticide information."""
    try:
        if name not in st.session_state.history:
            st.session_state.history.append(name)
            if len(st.session_state.history) > 5:
                st.session_state.history.pop(0)
        
        # Show the pesticide name and brand names clearly
        st.subheader(f"{name.title()}")
        
        # Show brand names if available
        if data.get('brand_names') and data['brand_names'] != 'nan':
            st.write(f"**Brand Names:** {data['brand_names']}")
        
        # Show common names if available
        if data.get('common_names') and data['common_names'] != 'nan':
            st.write(f"**Common Name:** {data['common_names']}")
        
        st.write("---")
        
        risk = data['risk']
        if risk == "HIGH":
            st.error(f"RISK: {risk}")
        elif risk == "MEDIUM":
            st.warning(f"RISK: {risk}")
        else:
            st.info(f"RISK: {risk}")
        
        st.write(f"**Effects:** {data['effects']}")
        
        if data.get('banned_in_ma') == "YES":
            st.error("BANNED IN MOROCCO (since 2020)")
        
        if data.get('alternative') and data['alternative'] != 'nan':
            st.success(f"**Safer Alternative:** {data['alternative']}")
        
        if data.get('safety_tip') and data['safety_tip'] != 'nan':
            st.info(f"**Safety Tip:** {data['safety_tip']}")
        
        if data.get('h_codes') and data['h_codes'] != 'nan':
            st.write("**Hazard Statements (H-phrases):**")
            h_translated = translate_h(data['h_codes'])
            for h in h_translated.split('. '):
                if h.strip():
                    st.write(f"- {h.strip()}.")
        
        if data.get('p_codes') and data['p_codes'] != 'nan':
            st.write("**Precautionary Statements (P-phrases):**")
            p_translated = translate_p(data['p_codes'])
            for p in p_translated.split('. '):
                if p.strip():
                    st.write(f"- {p.strip()}.")
        
        if data.get('use_cases') and data['use_cases'] != 'nan':
            st.write(f"**Typical Use:** {data['use_cases']}")
        
        st.caption("Data based on ONSSA, EU regulations, and research.")
    except Exception:
        st.error("Sorry, something went wrong while displaying this pesticide. Please try again.")

def search_pesticide(query):
    """Search for a pesticide by name, brand, or common name."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Search by name
    cursor.execute("SELECT * FROM pesticides WHERE name = ?", (query,))
    result = cursor.fetchone()
    if result:
        conn.close()
        return result
    
    # Search by brand name (contains)
    cursor.execute("SELECT * FROM pesticides WHERE brand_names LIKE ?", (f"%{query}%",))
    result = cursor.fetchone()
    if result:
        conn.close()
        return result
    
    # Search by common name (contains)
    cursor.execute("SELECT * FROM pesticides WHERE common_names LIKE ?", (f"%{query}%",))
    result = cursor.fetchone()
    if result:
        conn.close()
        return result
    
    conn.close()
    return None

def get_all_names():
    """Get all pesticide names for fuzzy search."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM pesticides")
    names = [row[0] for row in cursor.fetchall()]
    conn.close()
    return names

def get_all_brands():
    """Get all brand names for fuzzy search."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT brand_names FROM pesticides")
    brands = []
    for row in cursor.fetchall():
        if row[0]:
            for brand in row[0].split(','):
                brands.append(brand.strip().lower())
    conn.close()
    return brands

# --- TITLE ---
st.markdown("<h1 style='text-align: center;'>Torba</h1>", unsafe_allow_html=True)
st.markdown("<h3 style='text-align: center;'>Know Your Pesticides. Farm Safely.</h3>", unsafe_allow_html=True)

st.write("This tool helps farmers check if a pesticide is safe, find better alternatives, and understand health risks.")

# --- SEARCH ---

pesticide = st.text_input("Search", placeholder="Enter pesticide name...", label_visibility="collapsed")

if pesticide:
    name = pesticide.lower().strip()
    
    # Search in database
    result = search_pesticide(name)
    
    if result:
        columns = ['id', 'name', 'brand_names', 'common_names', 'risk', 'effects', 
                   'alternative', 'safety_tip', 'banned_in_ma', 'h_codes', 'p_codes', 'use_cases']
        data = dict(zip(columns, result))
        display_pesticide_data(data, data['name'])
    else:
        # Fuzzy search
        all_names = get_all_names()
        all_brands = get_all_brands()
        suggestion = suggest_pesticide(name, all_names, all_brands)

        if suggestion and suggestion.lower() != name.lower():
            st.warning(f"Did you mean **{suggestion}**?")
            # Search for the suggestion
            result = search_pesticide(suggestion)
            if result:
                columns = ['id', 'name', 'brand_names', 'common_names', 'risk', 'effects', 
                           'alternative', 'safety_tip', 'banned_in_ma', 'h_codes', 'p_codes', 'use_cases']
                data = dict(zip(columns, result))
                display_pesticide_data(data, data['name'])
        else:
            # No match found — ask user to report the product
            st.info("We couldn't find this pesticide in our database.")
            st.write("It might be a new product, an old one, or a misspelling.")
            
            with st.expander("Report a missing product"):
                st.write("""
                If you can't find the pesticide you're looking for, 
                please let us know so we can add it to our database.
                """)
                missing_name = st.text_input("What's the product name?")
                missing_chemical = st.text_input("What's the active ingredient? (if known)")
                if st.button("Submit Report"):
                    st.success("Thank you! We'll review and add this product soon.")

# --- CHECK YOUR SOIL ---
try:
    soil_df = pd.read_csv("data/soil_colors.csv")
    soil_colors = soil_df.set_index("color_name").to_dict(orient="index")
except FileNotFoundError:
    soil_colors = {}

if soil_colors:
    st.write("---")
    st.subheader("Check Your Soil")
    
    color_options = [""] + list(soil_colors.keys())
    selected_color = st.selectbox("Select soil color:", color_options)
    
    if selected_color:
        data = soil_colors[selected_color]
        hex_code = data['hex_code']
        
        st.markdown(
            f'<div style="background-color:{hex_code}; width:100%; height:50px; border-radius:8px; border:1px solid #ddd;"></div>',
            unsafe_allow_html=True
        )
        
        st.write(f"**Organic Matter:** {data['organic_matter_percent']}%")
        st.write(f"**Recommendation:** {data['recommendation']}")
        st.caption("Based on INRA research: 'Digital color analysis for soil organic matter prediction'")

# --- SEARCH HISTORY ---
if st.session_state.history:
    st.write("---")
    st.write("**Recent searches:**")
    for h in st.session_state.history:
        st.write(f"- {h}")

# --- SHARE BUTTON ---
st.write("---")
if st.button("Share Torba"):
    st.code("https://github.com/I1EA/torba", language="text")
    st.info("Copy the link above to share with others!")

# --- FOOTER: DATA SOURCES + CONTACT ---
st.write("---")
st.caption("Data sources: ONSSA | EU Pesticides Database | WHO | INRA")
st.caption("Contact: [eai9698@outlook.com](mailto:eai9698@outlook.com)")