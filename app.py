import streamlit as st
try:
    st.set_page_config(page_title="Facturas Espana", layout="wide", initial_sidebar_state="expanded")
except Exception:
    pass
from features.multi_language import render_language_selector
from features.tax_ai_advisor import render_sidebar_app_search
from features.facturas_espana_app import run_facturas_espana

selected_lang = render_language_selector()
render_sidebar_app_search(selected_lang)

if __name__ == "__main__":
    run_facturas_espana()
