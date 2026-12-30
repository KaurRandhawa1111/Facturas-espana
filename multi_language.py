import streamlit as st

TRANSLATIONS = {
    "English": {},
    "Spanish": {
        "Overview & Modelo 303/130": "Resumen y Modelo 303/130",
        "Invoices & Calculator": "Facturas y Calculadora"
    }
}

def render_language_selector():
    langs = list(TRANSLATIONS.keys())
    return st.sidebar.selectbox("Language / Idioma", langs, index=0)

def translate_ui(text_key, lang="English"):
    t = TRANSLATIONS.get(lang, {}).get(text_key, text_key)
    return str(t)