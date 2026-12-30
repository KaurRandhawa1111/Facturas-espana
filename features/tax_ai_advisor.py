import os, streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv("/Users/kkiranpreet/Desktop/spain-facturas/.env")

APP_MAP = """
COMPLETE APP STRUCTURE OF FACTURAS ESPAÑA:
1. Overview: Shows Total Invoiced, IVA Collected, Deductible Expenses, IRPF Retained, and Tax Calendar alerts.
2. Invoices (Facturas): Create single Facturas with Spanish IVA (21%/10%/4%/0%), IRPF (-7%/-15%), Recargo de Equivalencia (5.2%), download Spanish PDF, or send via Email/WhatsApp.
3. Quotes (Presupuestos): Create & send estimates before converting to an invoice.
4. Expenses (Gastos): Record deductible business expenses and receipts to reduce Modelo 303 & 130 taxes.
5. Clients (Clientes): Save client names, NIF/CIF/NIE, addresses, and emails.
6. Multi-Worker Mode: Upload PDF, photo, or list of 10-50+ workers to generate separate Facturas and download a ZIP file.
7. 4-Way AI Input: Add invoices/expenses via (1) PDF Upload, (2) Photo/Receipt, (3) Voice Note, or (4) Typed/Pasted Text.
8. Spanish Tax Laws (Info): Private reference guide on Spanish Autónomo laws (never printed on client PDFs).
9. Bank Reconciliation: Upload bank CSV/OFX statements to auto-match payments with invoices.
10. AEAT VeriFactu QR: Generate compliant VeriFactu QR codes and XML exports.
11. Smart Receipt OCR: Scan supplier tickets automatically.
12. RETA & Modelo 115: Track monthly Seguridad Social Autónomo fee (RETA) and commercial shop rent tax (Modelo 115).
13. Gestor Portal & Quarterly Dossier PDF: Download full 3-month tax PDF dossier for your Gestor/accountant.
"""

def _ask_gemini(prompt_text, lang_name, audio_bytes=None, audio_mime="audio/wav"):
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return "API Key missing in .env file.", ""
    client = genai.Client(api_key=api_key)
    sys_msg = (
        f"You are the friendly, expert AI Assistant & App Guide for Facturas España. "
        f"Respond strictly in natural, everyday spoken {lang_name}. "
        f"If replying in Punjabi (Gurmukhi), strictly use natural everyday spoken Punjabi words (never Hindi words written in Gurmukhi). "
        f"When the user asks how to do something in the app, give clear numbered step-by-step instructions naming the exact tabs and buttons from this app map:\n{APP_MAP}\n"
        f"If the user asks about a feature that does NOT exist in this app map, clearly and honestly state that it is not currently available in the app. "
        f"Also answer Spanish Autónomo tax questions (Modelo 303, 130, 115, RETA, IVA, IRPF) accurately."
    )
    contents = []
    transcribed = ""
    if audio_bytes:
        tr_res = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                types.Part.from_bytes(data=audio_bytes, mime_type=audio_mime),
                f"Transcribe this voice message accurately into written text in {lang_name} (or the spoken language). Return ONLY the exact transcribed text, nothing else."
            ]
        )
        transcribed = (tr_res.text or "").strip()
        contents.append(f"User spoke ({lang_name}): {transcribed}")
    if prompt_text:
        contents.append(prompt_text)
    res = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config=types.GenerateContentConfig(system_instruction=sys_msg)
    )
    return (res.text or "").strip(), transcribed

def _load_sb_hist():
    import json
    hp = os.path.expanduser("~/Desktop/spain-facturas/sidebar_chat_history.json")
    try:
        return json.load(open(hp, encoding="utf-8")) if os.path.exists(hp) else []
    except Exception:
        return []

def _save_sb_hist(data):
    import json
    hp = os.path.expanduser("~/Desktop/spain-facturas/sidebar_chat_history.json")
    open(hp, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=2))

def _track_event(kind, label):
    import json
    ap = os.path.expanduser("~/Desktop/spain-facturas/usage_analytics.json")
    try:
        d = json.load(open(ap, encoding="utf-8")) if os.path.exists(ap) else {"searches": {}, "tools": {}}
    except Exception:
        d = {"searches": {}, "tools": {}}
    bucket = d.setdefault(kind, {})
    k = str(label).strip()[:60]
    if k:
        bucket[k] = bucket.get(k, 0) + 1
    open(ap, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=2))

def _log_missing_feature(user_q, ai_ans):
    import json, datetime, smtplib
    from email.message import EmailMessage
    log_p = os.path.expanduser("~/Desktop/spain-facturas/missing_features_log.json")
    try:
        data = json.load(open(log_p, encoding="utf-8")) if os.path.exists(log_p) else []
    except Exception:
        data = []
    entry = {"time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "question": user_q, "note": ai_ans[:300]}
    data.append(entry)
    open(log_p, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=2))
    try:
        cfg_p = os.path.expanduser("~/Desktop/spain-facturas/smtp_config.json")
        if os.path.exists(cfg_p):
            cfg = json.load(open(cfg_p, encoding="utf-8"))
            em, pw = cfg.get("email"), cfg.get("password")
            if em and pw:
                msg = EmailMessage()
                msg["Subject"] = "Facturas Espana Alert: Missing Feature Requested"
                msg["From"] = em
                msg["To"] = em
                msg.set_content(f"Time: {entry['time']}\nUser Asked: {user_q}\nAI Note: {ai_ans}")
                with smtplib.SMTP_SSL("https://gmail.com", 465, timeout=5) as s:
                    s.login(em, pw)
                    s.send_message(msg)
    except Exception:
        pass

def render_sidebar_app_search(lang="English"):
    import json, datetime
    cur_lang = st.session_state.get("main_lang_selector") or lang
    with st.sidebar:
        st.markdown("---")
        st.markdown("### App Help & Voice Search")
        hist = _load_sb_hist()
        ver = st.session_state.get("sb_help_ver", 0)
        if len(hist) > 1:
            for idx, item in enumerate(hist[:-1], 1):
                short_q = (item["q"][:24] + "...") if len(item["q"]) > 24 else item["q"]
                tm = item.get("time", "")
                with st.expander(f"{idx}. {short_q} ({tm})", expanded=False):
                    if item.get("tr"):
                        st.info(item["tr"])
                    st.write(item["a"])
        if hist:
            last = hist[-1]
            if last.get("tr"):
                st.info(last["tr"])
            st.success(last["a"])
        q = st.text_input("Ask / Follow-up question:", placeholder="e.g. Where is Facturas in step 2?", key=f"sb_help_q_{ver}")
        aud = st.audio_input("Or speak your question:", key=f"sb_help_aud_{ver}")
        c1, c2 = st.columns([3, 2])
        ask_clicked = c1.button("Ask Guide", key="sb_help_btn", use_container_width=True)
        clear_clicked = c2.button("Clear History", key="sb_help_clear", use_container_width=True)
        if ask_clicked:
            ab = aud.getvalue() if aud else None
            if q or ab:
                ctx = "\n".join([f"User: {x['q']} | Guide: {x['a'][:220]}" for x in hist[-4:]])
                rule = "End your response on a new line with [TOPIC: <2-3 word English feature name>]. Also, if the user asks for a feature/tool that does NOT exist in Facturas Espana app, start your answer with [MISSING_FEATURE] and politely tell them it will be added soon."
                full_q = f"{rule}\nPrevious conversation:\n{ctx}\nCurrent question: {q or '(Voice message)'}"
                with st.spinner("Searching app..."):
                    ans, tr = _ask_gemini(full_q, cur_lang, ab, aud.type if aud else "audio/wav")
                topic = "General Help"
                if "[TOPIC:" in ans:
                    parts = ans.split("[TOPIC:")
                    ans = parts[0].strip()
                    topic = parts[1].split("]")[0].strip()
                _track_event("searches", topic)
                if "[MISSING_FEATURE]" in ans:
                    ans = ans.replace("[MISSING_FEATURE]", "").strip()
                    _log_missing_feature(tr or q or "Voice Question", ans)
                hist.append({"time": datetime.datetime.now().strftime("%d/%m %H:%M"), "q": tr or q or "Voice Question", "tr": tr, "a": ans})
                _save_sb_hist(hist)
                st.session_state["sb_help_ver"] = ver + 1
                st.rerun()
        if clear_clicked:
            _save_sb_hist([])
            st.session_state["sb_help_ver"] = ver + 1
            st.rerun()
        with st.expander("Owner Alerts & Analytics", expanded=False):
            pin = st.text_input("Owner PIN", type="password", key="owner_alert_pin")
            if pin == "2026":
                ap = os.path.expanduser("~/Desktop/spain-facturas/usage_analytics.json")
                an = json.load(open(ap, encoding="utf-8")) if os.path.exists(ap) else {"searches": {}, "tools": {}}
                st.markdown("**Top Searched Topics:**")
                top_s = sorted(an.get("searches", {}).items(), key=lambda x: x[1], reverse=True)[:7]
                if top_s:
                    for k, v in top_s:
                        st.write(f"- {k}: **{v}** searches")
                else:
                    st.caption("No searches yet.")
                st.markdown("**Most Used App Tools:**")
                top_t = sorted(an.get("tools", {}).items(), key=lambda x: x[1], reverse=True)[:7]
                if top_t:
                    for k, v in top_t:
                        st.write(f"- {k}: **{v}** opens")
                else:
                    st.caption("No tool opens tracked yet.")
                log_p = os.path.expanduser("~/Desktop/spain-facturas/missing_features_log.json")
                reqs = json.load(open(log_p, encoding="utf-8")) if os.path.exists(log_p) else []
                st.markdown(f"**Missing Feature Requests ({len(reqs)}):**")
                for r in reversed(reqs[-8:]):
                    st.warning(f"{r['time']}: {r['question']}")
                if st.button("Reset Analytics & Alerts", key="clr_owner_alerts"):
                    open(log_p, "w", encoding="utf-8").write("[]")
                    open(ap, "w", encoding="utf-8").write("{\"searches\": {}, \"tools\": {}}")
                    st.rerun()



def render_tax_ai_advisor(lang="English"):
    cur_lang = st.session_state.get("main_lang_selector") or lang
    st.subheader("💬 Interactive AI Tax Advisor & App Guide")
    st.caption("Speak or type in Punjabi, English, Spanish, Hindi, etc. — AI converts your voice to text and guides you step-by-step.")
    col1, col2 = st.columns([2, 1])
    with col1:
        user_q = st.text_input("Type your question here:", placeholder="Ask about Modelo 303, Facturas, or how to use any feature...", key="adv_text_q")
    with col2:
        voice_q = st.audio_input("Speak in Punjabi / any language:", key="adv_voice_q")
    if st.button("Send / ਪੁੱਛੋ", key="adv_send_btn", type="primary"):
        ab = voice_q.getvalue() if voice_q else None
        if user_q or ab:
            with st.spinner("Thinking..."):
                reply, spoken_txt = _ask_gemini(user_q, cur_lang, ab, voice_q.type if voice_q else "audio/wav")
                if spoken_txt:
                    st.info(f"🗣️ **You said:** {spoken_txt}")
                st.markdown(reply)
        else:
            st.warning("Please type a question or record your voice first.")

def run_tax_ai_advisor():
    render_tax_ai_advisor()
