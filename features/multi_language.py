import urllib.request, urllib.parse, json, time, streamlit as st
from deep_translator import MyMemoryTranslator

LANGS = {"English": ("en", "en-GB"), "Punjabi": ("pa", "pa-IN"), "Spanish": ("es", "es-ES"), "Hindi": ("hi", "hi-IN"), "Romanian": ("ro", "ro-RO"), "Arabic": ("ar", "ar-SA"), "French": ("fr", "fr-FR"), "Urdu": ("ur", "ur-PK")}

@st.cache_data(show_spinner=False)
def _live_tr(text, lang_name):
    if lang_name == "English" or not text:
        return text
    g_code, m_code = LANGS.get(lang_name, ("en", "en-GB"))
    try:
        url = "https://googleapis.com" + g_code + "&dt=t&q=" + urllib.parse.quote(text)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        res = json.loads(urllib.request.urlopen(req, timeout=4).read().decode("utf-8"))
        out = "".join(seg[0] for seg in res[0] if seg[0])
        if out:
            return out
    except Exception:
        pass
    try:
        return MyMemoryTranslator(source="en-GB", target=m_code).translate(text)
    except Exception:
        return text

def render_language_selector():
    return st.sidebar.selectbox("Google Translate (Live)", list(LANGS.keys()), index=0, key="main_lang_selector")

def translate_ui(text_key, lang="English"):
    cur = st.session_state.get("main_lang_selector") or lang
    clean = str(text_key).replace("_", " ").title() if "_" in str(text_key) and " " not in str(text_key) else str(text_key)
    return _live_tr(clean, cur)
