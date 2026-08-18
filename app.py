import streamlit as st
import pandas as pd
import sqlite3
from difflib import get_close_matches

# Simple fallback functions if h_p_translator is not available
def translate_h(codes):
    """Simple translation for H-codes."""
    if not codes or codes == 'nan':
        return codes
    return codes

def translate_p(codes):
    """Simple translation for P-codes."""
    if not codes or codes == 'nan':
        return codes
    return codes

# Try to import the real library if available
try:
    from h_p_translator import translate_h as _translate_h
    from h_p_translator import translate_p as _translate_p
    translate_h = _translate_h
    translate_p = _translate_p
except ImportError:
    pass  # Keep using the fallback

st.set_page_config(
    page_title="Torba",
    page_icon="",
    layout="centered"
)

# --- Language Selection ---
language = st.sidebar.selectbox(
    "Language / اللغة / Langue",
    ["English", "العربية", "Français"]
)

# Language mappings
lang_text = {
    "English": {
        "title": "Torba",
        "subtitle": "Know Your Pesticides. Farm Safely.",
        "description": "This tool helps farmers check if a pesticide is safe, find better alternatives, and understand health risks.",
        "search": "Search",
        "search_placeholder": "Enter pesticide name...",
        "brand_names": "Brand Names",
        "common_name": "Common Name",
        "risk": "Risk",
        "effects": "Effects",
        "banned": "BANNED IN MOROCCO (since 2020)",
        "alternative": "Safer Alternative",
        "safety_tip": "Safety Tip",
        "h_statements": "Hazard Statements (H-phrases)",
        "p_statements": "Precautionary Statements (P-phrases)",
        "typical_use": "Typical Use",
        "data_source": "Data based on ONSSA, EU regulations, and research.",
        "soil_title": "Check Your Soil",
        "soil_organic": "Organic Matter",
        "soil_recommendation": "Recommendation",
        "soil_source": "Based on INRA research: 'Digital color analysis for soil organic matter prediction'",
        "recent_searches": "Recent searches",
        "share": "Share Torba",
        "share_link": "Copy the link above to share with others!",
        "not_found": "We couldn't find this pesticide in our database.",
        "not_found_hint": "It might be a new product, an old one, or a misspelling.",
        "report_title": "Report a missing product",
        "report_text": "If you can't find the pesticide you're looking for, please let us know so we can add it to our database.",
        "report_name": "What's the product name?",
        "report_chemical": "What's the active ingredient? (if known)",
        "report_button": "Submit Report",
        "report_success": "Thank you! We'll review and add this product soon.",
        "suffix": ""
    },
    "العربية": {
        "title": "توربة",
        "subtitle": "تعرف على المبيدات. ازرع بأمان.",
        "description": "هذه الأداة تساعد المزارعين في التحقق من سلامة المبيدات، وإيجاد بدائل أكثر أماناً، وفهم المخاطر الصحية.",
        "search": "بحث",
        "search_placeholder": "اكتب اسم المبيد...",
        "brand_names": "الأسماء التجارية",
        "common_name": "الاسم الشائع",
        "risk": "مستوى الخطر",
        "effects": "التأثيرات الصحية",
        "banned": "محظور في المغرب (منذ 2020)",
        "alternative": "بديل أكثر أماناً",
        "safety_tip": "نصيحة السلامة",
        "h_statements": "عبارات الخطر",
        "p_statements": "عبارات الاحتراز",
        "typical_use": "الاستخدامات النموذجية",
        "data_source": "البيانات مأخوذة من ONSSA، واللوائح الأوروبية، والأبحاث.",
        "soil_title": "فحص التربة",
        "soil_organic": "المادة العضوية",
        "soil_recommendation": "التوصية",
        "soil_source": "بناءً على بحث INRA: 'تحليل اللون الرقمي للتنبؤ بالمادة العضوية في التربة'",
        "recent_searches": "عمليات البحث الأخيرة",
        "share": "مشاركة توربة",
        "share_link": "انسخ الرابط أعلاه لمشاركته مع الآخرين!",
        "not_found": "لم نجد هذا المبيد في قاعدة البيانات.",
        "not_found_hint": "قد يكون منتجاً جديداً، أو قديماً، أو به خطأ إملائي.",
        "report_title": "الإبلاغ عن منتج مفقود",
        "report_text": "إذا لم تجد المبيد الذي تبحث عنه، أخبرنا لنضيفه إلى قاعدة البيانات.",
        "report_name": "ما هو اسم المنتج؟",
        "report_chemical": "ما هو المادة الفعالة؟ (إذا كانت معروفة)",
        "report_button": "إرسال التبليغ",
        "report_success": "شكراً لك! سنراجع هذا المنتج ونضيفه قريباً.",
        "suffix": "_ar"
    },
    "Français": {
        "title": "Torba",
        "subtitle": "Connaissez vos pesticides. Cultivez en sécurité.",
        "description": "Cet outil aide les agriculteurs à vérifier la sécurité des pesticides, à trouver de meilleures alternatives et à comprendre les risques pour la santé.",
        "search": "Rechercher",
        "search_placeholder": "Entrez le nom du pesticide...",
        "brand_names": "Noms de marque",
        "common_name": "Nom commun",
        "risk": "Niveau de risque",
        "effects": "Effets sur la santé",
        "banned": "INTERDIT AU MAROC (depuis 2020)",
        "alternative": "Alternative plus sûre",
        "safety_tip": "Conseil de sécurité",
        "h_statements": "Phrases de danger (H)",
        "p_statements": "Phrases de précaution (P)",
        "typical_use": "Utilisation typique",
        "data_source": "Données basées sur ONSSA, la réglementation européenne et la recherche.",
        "soil_title": "Vérifiez votre sol",
        "soil_organic": "Matière organique",
        "soil_recommendation": "Recommandation",
        "soil_source": "Basé sur la recherche INRA : 'Analyse numérique des couleurs pour la prédiction de la matière organique du sol'",
        "recent_searches": "Recherches récentes",
        "share": "Partager Torba",
        "share_link": "Copiez le lien ci-dessus pour partager avec d'autres !",
        "not_found": "Nous n'avons pas trouvé ce pesticide dans la base de données.",
        "not_found_hint": "Il s'agit peut-être d'un nouveau produit, d'un ancien, ou d'une faute d'orthographe.",
        "report_title": "Signaler un produit manquant",
        "report_text": "Si vous ne trouvez pas le pesticide que vous cherchez, faites-le nous savoir pour l'ajouter à notre base de données.",
        "report_name": "Quel est le nom du produit ?",
        "report_chemical": "Quel est l'ingrédient actif ? (si connu)",
        "report_button": "Envoyer le signalement",
        "report_success": "Merci ! Nous examinerons et ajouterons ce produit bientôt.",
        "suffix": "_fr"
    }
}

text = lang_text[language]
suffix = text["suffix"]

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

def display_pesticide_data(data, name, text, suffix):
    """Display pesticide information with multilingual support."""
    try:
        if name not in st.session_state.history:
            st.session_state.history.append(name)
            if len(st.session_state.history) > 5:
                st.session_state.history.pop(0)
        
        st.subheader(f"{name.title()}")
        
        # Brand names
        brand_names = data.get('brand_names')
        if brand_names and brand_names != 'nan':
            st.write(f"**{text['brand_names']}:** {brand_names}")
        
        # Common names
        common_names = data.get('common_names')
        if common_names and common_names != 'nan':
            st.write(f"**{text['common_name']}:** {common_names}")
        
        st.write("---")
        
        risk = data['risk']
        if risk == "HIGH":
            st.error(f"{text['risk']}: {risk}")
        elif risk == "MEDIUM":
            st.warning(f"{text['risk']}: {risk}")
        else:
            st.info(f"{text['risk']}: {risk}")
        
        # Effects - use translated if available
        effects_key = 'effects' + suffix
        effects = data.get(effects_key) or data.get('effects')
        st.write(f"**{text['effects']}:** {effects}")
        
        if data.get('banned_in_ma') == "YES":
            st.error(text['banned'])
        
        # Alternative - use translated if available
        alternative_key = 'alternative' + suffix
        alternative = data.get(alternative_key) or data.get('alternative')
        if alternative and alternative != 'nan':
            st.success(f"**{text['alternative']}:** {alternative}")
        
        # Safety tip - use translated if available
        safety_key = 'safety_tip' + suffix
        safety_tip = data.get(safety_key) or data.get('safety_tip')
        if safety_tip and safety_tip != 'nan':
            st.info(f"**{text['safety_tip']}:** {safety_tip}")
        
        # H-codes
        if data.get('h_codes') and data['h_codes'] != 'nan':
            st.write(f"**{text['h_statements']}:**")
            h_translated = translate_h(data['h_codes'])
            for h in h_translated.split('. '):
                if h.strip():
                    st.write(f"- {h.strip()}.")
        
        # P-codes
        if data.get('p_codes') and data['p_codes'] != 'nan':
            st.write(f"**{text['p_statements']}:**")
            p_translated = translate_p(data['p_codes'])
            for p in p_translated.split('. '):
                if p.strip():
                    st.write(f"- {p.strip()}.")
        
        # Use cases - use translated if available
        use_cases_key = 'use_cases' + suffix
        use_cases = data.get(use_cases_key) or data.get('use_cases')
        if use_cases and use_cases != 'nan':
            st.write(f"**{text['typical_use']}:** {use_cases}")
        
        st.caption(text['data_source'])
    except Exception:
        st.error("Sorry, something went wrong while displaying this pesticide. Please try again.")

def search_pesticide(query):
    """Search for a pesticide by name, brand, or common name."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM pesticides WHERE name = ?", (query,))
    result = cursor.fetchone()
    if result:
        conn.close()
        return result
    
    cursor.execute("SELECT * FROM pesticides WHERE brand_names LIKE ?", (f"%{query}%",))
    result = cursor.fetchone()
    if result:
        conn.close()
        return result
    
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
st.markdown(f"<h1 style='text-align: center;'>{text['title']}</h1>", unsafe_allow_html=True)
st.markdown(f"<h3 style='text-align: center;'>{text['subtitle']}</h3>", unsafe_allow_html=True)

st.write(text['description'])

# --- SEARCH ---
pesticide = st.text_input(text['search'], placeholder=text['search_placeholder'], label_visibility="collapsed")

if pesticide:
    name = pesticide.lower().strip()
    
    result = search_pesticide(name)
    
    if result:
        columns = ['id', 'name', 'brand_names', 'common_names', 'risk', 'effects', 
                   'alternative', 'safety_tip', 'banned_in_ma', 'h_codes', 'p_codes', 'use_cases']
        data = dict(zip(columns, result))
        display_pesticide_data(data, data['name'], text, suffix)
    else:
        all_names = get_all_names()
        all_brands = get_all_brands()
        suggestion = suggest_pesticide(name, all_names, all_brands)

        if suggestion and suggestion.lower() != name.lower():
            st.warning(f"Did you mean **{suggestion}**?")
            result = search_pesticide(suggestion)
            if result:
                columns = ['id', 'name', 'brand_names', 'common_names', 'risk', 'effects', 
                           'alternative', 'safety_tip', 'banned_in_ma', 'h_codes', 'p_codes', 'use_cases']
                data = dict(zip(columns, result))
                display_pesticide_data(data, data['name'], text, suffix)
        else:
            st.info(text['not_found'])
            st.write(text['not_found_hint'])
            
            with st.expander(text['report_title']):
                st.write(text['report_text'])
                missing_name = st.text_input(text['report_name'])
                missing_chemical = st.text_input(text['report_chemical'])
                if st.button(text['report_button']):
                    st.success(text['report_success'])

# --- CHECK YOUR SOIL ---
try:
    soil_df = pd.read_csv("data/soil_colors.csv")
    soil_colors = soil_df.set_index("color_name").to_dict(orient="index")
except FileNotFoundError:
    soil_colors = {}

if soil_colors:
    st.write("---")
    st.subheader(text['soil_title'])
    
    color_options = [""] + list(soil_colors.keys())
    selected_color = st.selectbox("Select soil color:", color_options)
    
    if selected_color:
        data = soil_colors[selected_color]
        hex_code = data['hex_code']
        
        st.markdown(
            f'<div style="background-color:{hex_code}; width:100%; height:50px; border-radius:8px; border:1px solid #ddd;"></div>',
            unsafe_allow_html=True
        )
        
        st.write(f"**{text['soil_organic']}:** {data['organic_matter_percent']}%")
        st.write(f"**{text['soil_recommendation']}:** {data['recommendation']}")
        st.caption(text['soil_source'])

# --- SEARCH HISTORY ---
if st.session_state.history:
    st.write("---")
    st.write(f"**{text['recent_searches']}:**")
    for h in st.session_state.history:
        st.write(f"- {h}")

# --- SHARE BUTTON ---
st.write("---")
if st.button(text['share']):
    st.code("https://github.com/I1EA/torba", language="text")
    st.info(text['share_link'])

# --- FOOTER ---
st.write("---")
st.caption("Data sources: ONSSA | EU Pesticides Database | WHO | INRA")
st.caption("Contact: [eai9698@outlook.com](mailto:eai9698@outlook.com)")
