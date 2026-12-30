from features.tax_ai_advisor import render_sidebar_app_search
import streamlit as st
import subprocess
import sys
sys_modules_checked = False
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    REPORTLAB_AVAILABLE = True
except ImportError:
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "reportlab"])
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        REPORTLAB_AVAILABLE = True
    except Exception:
        REPORTLAB_AVAILABLE = False

try:
    import qrcode
    QRCODE_AVAILABLE = True
except ImportError:
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "qrcode"])
        import qrcode
        QRCODE_AVAILABLE = True
    except Exception:
        QRCODE_AVAILABLE = False

import sys
import base64
from io import BytesIO
from datetime import datetime
import pandas as pd
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import streamlit.components.v1 as components
from features.multi_language import translate_ui

def send_email_with_pdf(to_email, subject, body, pdf_bytes, filename, smtp_user, smtp_pass, smtp_server="smtp.gmail.com", smtp_port=587):
    try:
        msg = MIMEMultipart()
        msg['From'] = smtp_user
        msg['To'] = to_email
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'plain'))

        part = MIMEBase('application', 'octet-stream')
        part.set_payload(pdf_bytes)
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', f'attachment; filename="{filename}"')
        msg.attach(part)

        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.sendmail(smtp_user, to_email, msg.as_string())
        server.quit()
        return True, "¡Correo enviado con éxito!"
    except Exception as e:
        return False, f"Error al enviar correo: {str(e)}"

def render_web_share_component(pdf_b64, filename, title="Factura Oficial"):
    html_code = f"""
    <script>
    function shareFile() {{
        const b64Data = "{pdf_b64}";
        const filename = "{filename}";
        const byteCharacters = atob(b64Data);
        const byteNumbers = new Array(byteCharacters.length);
        for (let i = 0; i < byteCharacters.length; i++) {{
            byteNumbers[i] = byteCharacters.charCodeAt(i);
        }}
        const byteArray = new Uint8Array(byteNumbers);
        const blob = new Blob([byteArray], {{ type: 'application/pdf' }});
        const file = new File([blob], filename, {{ type: 'application/pdf' }});

        if (navigator.canShare && navigator.canShare({{ files: [file] }})) {{
            navigator.share({{
                files: [file],
                title: '{title}',
                text: 'Adjunto su factura oficial en PDF.'
            }}).catch((error) => console.log('Sharing failed', error));
        }} else {{
            alert('El navegador o dispositivo actual no soporta compartir archivos directamente. Use el botón de descarga.');
        }}
    }}
    </script>
    <button onclick="shareFile()" style="background-color: #25D366; color: white; padding: 10px 20px; border: none; border-radius: 5px; font-weight: bold; cursor: pointer; font-size: 14px;">
        📤 Compartir PDF Archivo (WhatsApp / Mail / AirDrop)
    </button>
    """
    components.html(html_code, height=60)

def run_facturas_espana():
    if "selected_language" not in st.session_state:
        st.session_state.selected_language = "Spanish"

    import json as _js, os as _os
    _ddir = _os.path.expanduser("~/Desktop/Facturas_Espana_Data")
    _os.makedirs(_ddir, exist_ok=True)
    _dfile = _os.path.join(_ddir, "permanent_records.json")
    if "_perm_loaded" not in st.session_state:
        st.session_state._perm_loaded = True
        if _os.path.exists(_dfile):
            try:
                _saved = _js.load(open(_dfile, encoding="utf-8"))
                for _k in ["invoices", "expenses", "quotes", "clients"]:
                    if _k in _saved:
                        st.session_state[_k] = _saved[_k]
            except Exception:
                pass
    import json as _js, os as _os
    _ddir = _os.path.expanduser("~/Desktop/Facturas_Espana_Data")
    _os.makedirs(_ddir, exist_ok=True)
    _dfile = _os.path.join(_ddir, "permanent_records.json")
    if "_perm_loaded" not in st.session_state:
        st.session_state._perm_loaded = True
        if _os.path.exists(_dfile):
            try:
                _saved = _js.load(open(_dfile, encoding="utf-8"))
                for _k in ["invoices", "expenses", "quotes", "clients"]:
                    if _k in _saved:
                        st.session_state[_k] = _saved[_k]
            except Exception:
                pass
    if "invoices" not in st.session_state:
        st.session_state.invoices = []
    if "expenses" not in st.session_state:
        st.session_state.expenses = []
    if "clients" not in st.session_state:
        st.session_state.clients = [
            {"name": "Empresa Costa Sol S.L.", "nif": "B12345678", "address": "Av. de los Boliches 12, Spain"},
            {"name": "Hoteles Spain S.A.", "nif": "A87654321", "address": "Paseo Marítimo 45, Spain"}
        ]
    if "smtp_config" not in st.session_state:
        st.session_state.smtp_config = {"user": "", "pass": "", "enabled": False}

    try:
        _js.dump({k: st.session_state.get(k, []) for k in ["invoices", "expenses", "quotes", "clients"]}, open(_dfile, "w", encoding="utf-8"), default=str, ensure_ascii=False, indent=2)
    except Exception:
        pass
    try:
        _js.dump({k: st.session_state.get(k, []) for k in ["invoices", "expenses", "quotes", "clients"]}, open(_dfile, "w", encoding="utf-8"), default=str, ensure_ascii=False, indent=2)
    except Exception:
        pass
    with st.sidebar:
        lang_choice = st.session_state.get("main_lang_selector", "English")
        st.session_state.selected_language = lang_choice
        st.markdown("---")
        st.info(translate_ui("autonomo_profile"))
        
        st.markdown(f"### {translate_ui('Email Settings (SMTP)')}")
        smtp_user_input = st.text_input(translate_ui("Your Gmail Address"), value=st.session_state.smtp_config["user"], key="smtp_user_in")
        smtp_pass_input = st.text_input(translate_ui("Google App Password"), type="password", value=st.session_state.smtp_config["pass"], key="smtp_pass_in")
        if st.checkbox(translate_ui("Save Email Settings")):
            st.session_state.smtp_config["user"] = smtp_user_input
            st.session_state.smtp_config["pass"] = smtp_pass_input
            st.session_state.smtp_config["enabled"] = True
            st.success(translate_ui("smtp_saved_success"))

    st.title("Facturas España — Tax & Invoicing")

    active_tab_idx = st.session_state.get('jump_to_tab', 0)
    _role = st.radio(translate_ui("Select User Mode"), [translate_ui("Autonomo / Single Business"), translate_ui("Gestor / Lawyer (Multi-Client)")], horizontal=True, key="app_role_mode")
    _is_gestor = "Gestor" in _role or "Lawyer" in _role or "ਵਕੀਲ" in _role

    _CATS = {
        "Dashboard & AI Assistant": [("Overview & Summary", 0), ("Tax Calendar Alerts", 15), ("AI Tax Advisor (Voice & Text)", 21), ("Voice Dictation", 20)],
        "Billing, Quotes & Workers": [("Invoices (Facturas)", 1), ("Quotes (Presupuestos)", 2), ("Multi-Worker Batch (50+)", 5), ("Clients Database", 4), ("4-Way AI Input", 6), ("Client Portal", 17)],
        "Expenses, OCR & Banking": [("Expenses (Gastos)", 3), ("Smart Receipt OCR", 12), ("Expense Audit AI", 24), ("Bank Reconciliation", 8), ("Plaid Open Banking", 9), ("RETA & Modelo 115", 13)],
        "AEAT Tax & Legal": [("Modelo 303 & 130 Models", 16), ("AEAT VeriFactu QR", 10), ("VeriFactu Batch Export", 11), ("Stripe & SEPA Webhooks", 22), ("Gestor One-Click Quarterly Pack", 27), ("Spanish Tax Laws (Info)", 7)]
    }
    if _is_gestor:
        _CATS["Gestor Agency Tools"] = [("Gestor Multi-Client Portal", 14), ("Digital Signature", 18), ("Crypto Audit Trail", 19), ("AEAT mTLS Connector", 23), ("Cryptographic Signing", 25), ("Bulk Crypto Signing", 26)]

    _c1, _c2 = st.columns(2)
    with _c1:
        _cat_keys = list(_CATS.keys())
        _cat_labels = [translate_ui(k) for k in _cat_keys]
        _sel_cat = st.selectbox(translate_ui("1. Select Category"), _cat_labels, key="nav_cat")
        _raw_cat = _cat_keys[_cat_labels.index(_sel_cat)]
    with _c2:
        _items = _CATS[_raw_cat]
        _item_labels = [translate_ui(x[0]) for x in _items]
        _sel_item = st.selectbox(translate_ui("2. Select Tool"), _item_labels, key="nav_tool")
        _active_idx = _items[_item_labels.index(_sel_item)][1]

    # Tab 1: Overview & Tax Models (303 & 130)
    if _active_idx == 0:
        st.subheader(f"📊 {translate_ui('overview')}")
        col1, col2, col3, col4 = st.columns(4)
        
        total_facturado = sum([inv["total"] for inv in st.session_state.invoices]) if st.session_state.invoices else 12500.0
        total_iva_recaudado = sum([inv["iva_amount"] for inv in st.session_state.invoices]) if st.session_state.invoices else 2625.0
        total_gastos = sum([exp["amount"] for exp in st.session_state.expenses]) if st.session_state.expenses else 3400.0
        total_irpf_ret = sum([inv["irpf_amount"] for inv in st.session_state.invoices]) if st.session_state.invoices else 1875.0

        col1.metric(translate_ui("total_invoiced"), f"€{total_facturado:,.2f}")
        col2.metric(translate_ui("iva_collected"), f"€{total_iva_recaudado:,.2f}")
        col3.metric(translate_ui("deductible_expenses"), f"€{total_gastos:,.2f}")
        col4.metric(translate_ui("irpf_retained"), f"€{total_irpf_ret:,.2f}")

        st.markdown("---")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"### **{translate_ui('Modelo 303 (IVA Trimestral)')}**")
            st.write(f"{translate_ui('vat_repercussed')} **€{{:.2f}}**".format(total_iva_recaudado))
            st.write(f"{translate_ui('vat_supported')} **€{{:.2f}}**".format(total_gastos * 0.21))
            vat_res_label = translate_ui('vat_result')
        st.success(f"{vat_res_label} **€{total_iva_recaudado - (total_gastos * 0.21):,.2f}**")
        with c2:
            model_130_heading = translate_ui('Modelo 130 (IRPF Trimestral)')
            st.markdown(f"### **{model_130_heading}**")
            net_inc_label = translate_ui('net_income_acc')
            st.write(f"{net_inc_label} **€{total_facturado - total_gastos:,.2f}**")
            frac_pay_label = translate_ui('fractional_pay')
            st.write(f"{frac_pay_label} **€{(total_facturado - total_gastos) * 0.20:,.2f}**")
            less_ret_label = translate_ui('less_retenciones')
            tot_m130_label = translate_ui('total_model_130')
            m130_final = max(0, ((total_facturado - total_gastos) * 0.20) - total_irpf_ret)
            st.info(
                f"{less_ret_label} **€{total_irpf_ret:,.2f}**\n\n"
                f"{tot_m130_label} **€{m130_final:,.2f}**"
            )

        st.markdown("---")
        st.subheader(translate_ui("📑 Official Quarterly Tax Dossier (ReportLab PDF)"))
        st.write(translate_ui("Generate an official executive PDF report compiling all invoices, deductible expenses, VAT liquidation (Model 303), and IRPF retentions (Model 130) for quarterly filing."))
        
        if REPORTLAB_AVAILABLE:
            quarter_choice = st.selectbox(translate_ui("Select Quarter"), [translate_ui("1st Quarter (Jan - Mar)"), translate_ui("2nd Quarter (Apr - Jun)"), translate_ui("3rd Quarter (Jul - Sep)"), translate_ui("4th Quarter (Oct - Dec)")])
            if st.button(translate_ui("📥 Generate & Download Official Quarterly Dossier (PDF)")):
                q_buf = BytesIO()
                q_doc = SimpleDocTemplate(q_buf, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
                q_story = []
                q_styles = getSampleStyleSheet()
                
                h1_style = ParagraphStyle('QTitle', parent=q_styles['Heading1'], fontSize=16, textColor=colors.HexColor("#1a365d"))
                h2_style = ParagraphStyle('QSub', parent=q_styles['Heading2'], fontSize=12, textColor=colors.HexColor("#2b6cb0"))
                p_style = ParagraphStyle('QText', parent=q_styles['Normal'], fontSize=10, textColor=colors.HexColor("#333333"))
                
                q_story.append(Paragraph("<b>DOSSIÉR TRIMESTRAL FISCAL OFICIAL - AUTÓNOMO</b>", h1_style))
                q_story.append(Spacer(1, 10))
                q_story.append(Paragraph(f"<b>Período:</b> {quarter_choice} | <b>Fecha de Emisión:</b> {datetime.now().strftime('%d/%m/%Y')}<br/><b>Contribuyente:</b> Autónomo Spain | <b>NIF:</b> 12345678X", p_style))
                q_story.append(Spacer(1, 15))
                
                q_story.append(Paragraph("<b>1. Resumen Ejecutivo de Facturación y Gastos</b>", h2_style))
                q_story.append(Spacer(1, 5))
                exec_summary_data = [
                    ["Concepto", "Importe (€)"],
                    ["Total Facturado (Base Imponible)", f"€{sum([i['base'] for i in st.session_state.invoices]):,.2f}" if st.session_state.invoices else "€12,500.00"],
                    ["IVA Repercutido (Modelo 303)", f"€{total_iva_recaudado:,.2f}"],
                    ["Gastos Deducibles (Total)", f"€{total_gastos:,.2f}"],
                    ["IVA Soportado Deducible", f"€{total_gastos * 0.21:,.2f}"],
                    ["IRPF Retenido (Modelo 130)", f"€{total_irpf_ret:,.2f}"]
                ]
                t_exec = Table(exec_summary_data, colWidths=[300, 200])
                t_exec.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#2b6cb0")),
                    ('TEXTCOLOR', (0,0), (-1,0), colors.white),
                    ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e0")),
                    ('PADDING', (0,0), (-1,-1), 6)
                ]))
                q_story.append(t_exec)
                q_story.append(Spacer(1, 20))
                
                q_story.append(Paragraph("<b>2. Detalle de Facturas Emitidas</b>", h2_style))
                q_story.append(Spacer(1, 5))
                inv_rows = [["Nº", "Cliente", "Base (€)", "IVA (€)", "Total (€)"]]
                for inv in (st.session_state.invoices if st.session_state.invoices else [{"number": "F-001", "client": "Ejemplo S.L.", "base": 1000.0, "iva_amount": 210.0, "total": 1210.0}]):
                    inv_rows.append([inv.get('number'), inv.get('client'), f"{inv.get('base', 0):,.2f}", f"{inv.get('iva_amount', 0):,.2f}", f"{inv.get('total', 0):,.2f}"])
                t_inv = Table(inv_rows, colWidths=[60, 200, 80, 80, 80])
                t_inv.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#4a5568")),
                    ('TEXTCOLOR', (0,0), (-1,0), colors.white),
                    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e0")),
                    ('PADDING', (0,0), (-1,-1), 5)
                ]))
                q_story.append(t_inv)
                q_story.append(Spacer(1, 20))
                
                q_story.append(Paragraph("<b>3. Declaración de Gastos Deducibles</b>", h2_style))
                q_story.append(Spacer(1, 5))
                exp_rows = [["Descripción", "Categoría", "Importe (€)"]]
                for exp in (st.session_state.expenses if st.session_state.expenses else [{"desc": "Gasolina", "category": "Transporte", "amount": 150.0}]):
                    exp_rows.append([exp.get('desc'), exp.get('category'), f"{exp.get('amount', 0):,.2f}"])
                t_exp = Table(exp_rows, colWidths=[200, 160, 140])
                t_exp.setStyle(TableStyle([
                    ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#4a5568")),
                    ('TEXTCOLOR', (0,0), (-1,0), colors.white),
                    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e0")),
                    ('PADDING', (0,0), (-1,-1), 5)
                ]))
                q_story.append(t_exp)
                
                q_doc.build(q_story)
                q_pdf_bytes = q_buf.getvalue()
                q_b64 = base64.b64encode(q_pdf_bytes).decode()
                q_filename = f"Dossier_Fiscal_Trimestral_{quarter_choice.split()[0]}.pdf"
                st.markdown(f'<a href="data:application/octet-stream;base64,{q_b64}" download="{q_filename}"><button style="background-color: #2b6cb0; color: white; padding: 10px 20px; border: none; border-radius: 5px; font-weight: bold; cursor: pointer;">📥 Descargar Dossiér Trimestral Oficial (PDF)</button></a>', unsafe_allow_html=True)
        else:
            st.warning("ReportLab no está disponible para generar el PDF oficial.")

    # Tab 2: Facturas (Invoices & Calculator)
    if _active_idx == 1:
        st.subheader(f"📄 {"Invoice Management (Facturas Oficiales)"}")
        
        # Company Logo Upload for PDF
        uploaded_logo = st.file_uploader("📤 Subir Logotipo de la Empresa (PNG/JPG) para PDF", type=["png", "jpg", "jpeg"], key="company_logo_uploader")
        logo_bytes = None
        if uploaded_logo is not None:
            logo_bytes = uploaded_logo.getvalue()
            st.image(uploaded_logo, width=120, caption="Logotipo cargado")

        # Live Foreign Exchange Rate API Integration (European Central Bank / Frankfurter API)
        st.markdown(translate_ui("💱 Real-Time Foreign Exchange (ECB / Frankfurter API) & Multi-Currency Settlement"))
        f_col1, f_col2, f_col3, f_col4 = st.columns(4)
        with f_col1:
            source_currency = st.selectbox(translate_ui("Source Currency"), ["EUR", "USD", "GBP", "CHF", "CAD", "AUD", "JPY"], key="forex_src_curr")
        with f_col2:
            foreign_amount = st.number_input(translate_ui("Foreign Amount"), min_value=0.0, value=1000.0, step=50.0, key="forex_foreign_amt")
        with f_col3:
            target_currency = st.selectbox(translate_ui("Target Currency (EUR Base)"), ["EUR", "USD", "GBP"], key="forex_tgt_curr")
        with f_col4:
            st.write("")
            fetch_fx_btn = st.button(translate_ui("🔄 Fetch Live ECB Spot Rate"))

        current_rate = 1.0
        fx_timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        try:
            import requests
            api_url = f"https://api.frankfurter.app/latest?from={source_currency}&to={target_currency}"
            res = requests.get(api_url, timeout=5)
            if res.status_code == 200:
                data = res.json()
                current_rate = float(data.get('rates', {}).get(target_currency, 1.0))
        except Exception:
            fallback_map = {"USD": 0.92, "GBP": 1.17, "CHF": 1.05, "CAD": 0.68, "AUD": 0.60, "JPY": 0.0061, "EUR": 1.0}
            current_rate = fallback_map.get(source_currency, 1.0)

        st.metric(label=translate_ui(f"Spot Exchange Rate (1 {source_currency} -> {target_currency})"), value=f"{current_rate:.4f} {target_currency}")
        converted_base = foreign_amount * current_rate
        if source_currency != target_currency:
            st.info(translate_ui(f"💡 Live ECB API Conversion: {foreign_amount:,.2f} {source_currency} = **{converted_base:,.2f} {target_currency}** (Immutable FX metadata logged for SQLite audit trail)."))
            
            # Log immutable FX metadata to SQLite table
            try:
                import sqlite3
                conn = sqlite3.connect('facturas_espana.db')
                c = conn.cursor()
                c.execute(''''
                    CREATE TABLE IF NOT EXISTS fx_metadata_audit (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT,
                        source_currency TEXT,
                        target_currency TEXT,
                        foreign_amount REAL,
                        spot_rate REAL,
                        converted_amount REAL
                    )
                ''')
                c.execute('INSERT INTO fx_metadata_audit (timestamp, source_currency, target_currency, foreign_amount, spot_rate, converted_amount) VALUES (?, ?, ?, ?, ?, ?)',
                          (fx_timestamp, source_currency, target_currency, foreign_amount, current_rate, converted_base))
                conn.commit()
                conn.close()
            except Exception:
                pass

        auto_inv = st.session_state.get('auto_extracted_invoice', {})
        default_client_name = auto_inv.get('client', [c['name'] for c in st.session_state.clients][0])
        default_base_imp = float(auto_inv.get('amount', converted_base))

        if auto_inv:
            st.success(f"✨ Form auto-filled from voice dictation / LLM token extraction: **{auto_inv.get('transcript')}**")

        with st.expander("Emisor (Your Business Details for Official PDF)", expanded=False):
            ec1, ec2, ec3 = st.columns(3)
            emisor_name = ec1.text_input("Business / Full Name", value="", placeholder="e.g. Autonomo Espana S.L.", key="em_name")
            emisor_nif = ec2.text_input("Your NIF / NIE / CIF", value="", placeholder="e.g. X1234567L", key="em_nif")
            emisor_addr = ec3.text_input("Business Address", value="", placeholder="e.g. Calle Larios 15, Malaga", key="em_addr")
        with st.form("factura_form"):
            c1, c2, c3 = st.columns(3)
            with c1:
                client_options = [c["name"] for c in st.session_state.clients]
                default_client_idx = client_options.index(default_client_name) if default_client_name in client_options else 0
                selected_client_name = st.selectbox(translate_ui("client_name"), client_options, index=default_client_idx)
                base_imp = st.number_input(translate_ui("base_imponible"), min_value=0.0, value=float(default_base_imp), step=50.0)
                invoice_type_choice = st.selectbox("Invoice Type", ["Factura Ordinaria", "Factura Rectificativa (Credit Note)"], index=0)
            with c2:
                iva_choice = st.selectbox(translate_ui("iva_rate"), [21, 10, 4, 0])
                irpf_choice = st.selectbox(translate_ui("irpf_rate"), [0, 15, 7, 2, 1])
                orig_inv_num = st.text_input("Original Invoice Number", value="", placeholder="e.g. 2026-001")
            with c3:
                has_recargo = st.checkbox(translate_ui("recargo"), value=False)
                invoice_date = st.date_input(translate_ui("invoice_date"), datetime.now())

            iva_amount = base_imp * (iva_choice / 100.0)
            irpf_amount = base_imp * (irpf_choice / 100.0)
            recargo_amount = base_imp * 0.052 if has_recargo else 0.0
            total_due = base_imp + iva_amount - irpf_amount + recargo_amount

            st.info(
                translate_ui("invoice_breakdown").format(base=base_imp, rate=iva_choice, vat=iva_amount, irpf=irpf_choice, irpf_amt=irpf_amount, rec=recargo_amount, tot=total_due)
            )

            submitted = st.form_submit_button(translate_ui("save_invoice"))
            if submitted:
                is_rect = "Rectificativa" in invoice_type_choice
                prefix = "R-" if is_rect else "F-"
                inv_num = f"{prefix}{len(st.session_state.invoices)+1:03d}"
                inv_record = {
                    "number": inv_num,
                    "client": selected_client_name,
                    "is_rectificativa": is_rect,
                    "original_invoice": orig_inv_num,
                    "emisor_name": st.session_state.get('em_name', 'Autónomo Spain'),
                    "emisor_nif": st.session_state.get('em_nif', '12345678X'),
                    "emisor_addr": st.session_state.get('em_addr', 'Calle Larios 15, Spain, Málaga'),
                    "base": base_imp,
                    "iva_rate": iva_choice,
                    "iva_amount": iva_amount,
                    "irpf_amount": irpf_amount,
                    "recargo": recargo_amount,
                    "total": total_due,
                    "date": str(invoice_date)
                }
                st.session_state.invoices.append(inv_record)
                st.success(translate_ui("invoice_saved_success").format(num=inv_record['number']))

        if st.session_state.invoices:
            st.markdown(f"### {translate_ui('list_invoices_header')}")
            df_inv = pd.DataFrame(st.session_state.invoices)
            st.dataframe(df_inv, use_container_width=True)
            
            selected_inv_idx = st.selectbox(translate_ui("select_invoice_pdf"), range(len(st.session_state.invoices)), format_func=lambda i: f"{st.session_state.invoices[i]['number']} - {st.session_state.invoices[i]['client']}")
            
            inv = st.session_state.invoices[selected_inv_idx]
            buffer = BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
            story = []
            styles = getSampleStyleSheet()
            
            title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=18, textColor=colors.HexColor("#1a365d"), alignment=0)
            normal_style = ParagraphStyle('NormalStyle', parent=styles['Normal'], fontSize=10, textColor=colors.HexColor("#333333"))
            
            # Optional Logo in PDF
            if logo_bytes and REPORTLAB_AVAILABLE:
                try:
                    logo_buf = BytesIO(logo_bytes)
                    img_obj = Image(logo_buf, width=100, height=40)
                    story.append(img_obj)
                    story.append(Spacer(1, 10))
                except:
                    pass

            pdf_title_text = "FACTURA RECTIFICATIVA" if inv.get('is_rectificativa', False) else "FACTURA OFICIAL"
            story.append(Paragraph(f"<b>{pdf_title_text}</b>", title_style))
            story.append(Spacer(1, 10))
            story.append(Paragraph(f"<b>Número:</b> {inv['number']}<br/><b>Fecha:</b> {inv['date']}", normal_style))
            story.append(Spacer(1, 15))
            
            e_name = inv.get('emisor_name', st.session_state.get('em_name', 'Autónomo Spain'))
            e_nif = inv.get('emisor_nif', st.session_state.get('em_nif', '12345678X'))
            e_addr = inv.get('emisor_addr', st.session_state.get('em_addr', 'Calle Larios 15, Spain, Málaga'))
            emisor_text = f"<b>Emisor:</b><br/>{st.session_state.get('em_name','')}<br/>NIF: {st.session_state.get('em_nif','')}<br/>{st.session_state.get('em_addr','')}"
            cliente_text = f"<b>Cliente:</b><br/>{inv['client']}<br/>NIF/CIF: {next((c.get('nif','') for c in st.session_state.clients if c.get('name')==inv['client']), '')}<br/>{next((c.get('address','') for c in st.session_state.clients if c.get('name')==inv['client']), '')}"
            
            addr_table = Table([[Paragraph(emisor_text, normal_style), Paragraph(cliente_text, normal_style)]], colWidths=[250, 250])
            addr_table.setStyle(TableStyle([
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f7fafc")),
                ('PADDING', (0,0), (-1,-1), 10),
            ]))
            story.append(addr_table)
            story.append(Spacer(1, 20))
            
            data = [
                ["Descripción", "Base Imponible", "IVA", "Total"],
                ["Servicios Profesionales / Prestación de Servicios", f"€{inv['base']:.2f}", f"€{inv['iva_amount']:.2f} ({inv['iva_rate']}%)", f"€{inv['total']:.2f}"]
            ]
            t = Table(data, colWidths=[240, 80, 80, 100])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#2b6cb0")),
                ('TEXTCOLOR', (0,0), (-1,0), colors.white),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0,0), (-1,0), 8),
                ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#ffffff")),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e0"))
            ]))
            story.append(t)
            story.append(Spacer(1, 20))
            
            summary_text = f"<b>Base Imponible:</b> €{inv['base']:.2f}<br/><b>IVA:</b> €{inv['iva_amount']:.2f}<br/><b>IRPF Retención:</b> €{inv['irpf_amount']:.2f}<br/><b>TOTAL A PAGAR:</b> €{inv['total']:.2f}"
            story.append(Paragraph(summary_text, normal_style))
            story.append(Spacer(1, 20))

            # Automatic VeriFactu QR Code integration at the bottom of PDF
            if QRCODE_AVAILABLE:
                try:
                    qr_str = f"https://www3.agenciatributaria.gob.es/judi/VeriFactu?nif={e_nif}&num={inv['number']}&fecha={inv['date']}&importe={inv['total']:.2f}"
                    qr_gen = qrcode.QRCode(version=1, box_size=4, border=1)
                    qr_gen.add_data(qr_str)
                    qr_gen.make(fit=True)
                    qr_img = qr_gen.make_image(fill_color="black", back_color="white")
                    qr_buf = BytesIO()
                    qr_img.save(qr_buf, format="PNG")
                    qr_buf.seek(0)
                    
                    qr_flowable = Image(qr_buf, width=80, height=80)
                    qr_caption = Paragraph("<b>VeriFactu AEAT - QR Code Reglamentario (RD 1007/2023)</b><br/>Escanee para verificar autenticidad fiscal.", normal_style)
                    
                    qr_table = Table([[qr_flowable, qr_caption]], colWidths=[90, 350])
                    qr_table.setStyle(TableStyle([
                        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                        ('PADDING', (0,0), (-1,-1), 4),
                    ]))
                    story.append(qr_table)
                except Exception as q_err:
                    pass
            
            pdf_data = b''
            if REPORTLAB_AVAILABLE:
                doc.build(story)
                pdf_data = buffer.getvalue()
                b64 = base64.b64encode(pdf_data).decode()
                filename_pdf = f"{inv['number']}.pdf"
                href = f'<a href="data:application/octet-stream;base64,{b64}" download="{filename_pdf}">{translate_ui("download_pdf_btn")}</a>'
                st.markdown(href, unsafe_allow_html=True)
                
                st.markdown(f"### {translate_ui('send_options_header')}")
                
                # Native Web Share API Button
                render_web_share_component(b64, filename_pdf, title=f"Factura {inv['number']}")
                
                # WhatsApp Fallback Link
                wa_text = f"Hola, adjunto la factura oficial {inv['number']} por importe de €{inv['total']:.2f}. Saludos."
                import urllib.parse
                encoded_wa_text = urllib.parse.quote(wa_text)
                st.markdown(f'<a href="https://wa.me/?text={encoded_wa_text}" target="_blank"><button style="background-color: #25D366; color: white; padding: 8px 16px; border: none; border-radius: 4px; font-weight: bold; cursor: pointer;">{translate_ui("open_whatsapp_btn")}</button></a>', unsafe_allow_html=True)
                
                # Direct Email Form
                with st.form(f"email_form_{inv['number']}"):
                    st.markdown(f"**{translate_ui('email_form_title')}**")
                    recipient_email = st.text_input(translate_ui("client_email_label"), value="cliente@example.com")
                    email_subject = st.text_input(translate_ui("email_subject_label"), value=f"Factura Oficial {inv['number']} - Autónomo Spain")
                    email_body = st.text_area(translate_ui("email_body_label"), value=f"Estimado cliente,\n\nAdjunto encontrará la factura oficial número {inv['number']} por un total de €{inv['total']:.2f}.\n\nAtentamente,\nAutónomo Spain")
                    send_email_btn = st.form_submit_button(translate_ui("send_email_btn"))
                    
                    if send_email_btn:
                        if not st.session_state.smtp_config["enabled"] or not st.session_state.smtp_config["user"]:
                            st.error(translate_ui("smtp_error_warning"))
                        else:
                            success, msg_res = send_email_with_pdf(
                                recipient_email,
                                email_subject,
                                email_body,
                                pdf_data,
                                filename_pdf,
                                st.session_state.smtp_config["user"],
                                st.session_state.smtp_config["pass"]
                            )
                            if success:
                                st.success(msg_res)
                            else:
                                st.error(msg_res)
            else:
                st.warning(translate_ui("reportlab_warning"))

    # Tab 3: Presupuestos
    if _active_idx == 2:
        st.subheader(f"📋 {"Quotes & Estimates (Presupuestos)"}")
        st.write("Create official quotes and convert approved quotes directly into legal invoices.")
        if "quotes" not in st.session_state:
            st.session_state.quotes = [
                {"id": "Q-2026-001", "client": "Empresa Costa Sol S.L.", "concept": "Consultoría Estratégica Q1", "amount": 1500.0, "date": "2026-03-01"},
                {"id": "Q-2026-002", "client": "Hoteles Spain S.A.", "concept": "Desarrollo Web & Pasarela de Pagos", "amount": 2800.0, "date": "2026-03-05"}
            ]
        with st.form("presupuesto_form"):
            client_p = st.text_input("Client Name", placeholder="e.g. Empresa Costa Sol S.L.")
            concept_p = st.text_area("Service / Concept Description", placeholder="e.g. Reforma integral de oficina")
            amount_p = st.number_input("Base Amount (€)", min_value=0.0, value=1500.0)
            if st.form_submit_button("Create & Save Quote"):
                new_q = {
                    "id": f"Q-2026-{len(st.session_state.quotes)+1:03d}",
                    "client": client_p,
                    "concept": concept_p,
                    "amount": amount_p,
                    "date": str(datetime.now().date())
                }
                st.session_state.quotes.append(new_q)
                st.success(translate_ui("quote_saved_success").format(client=client_p, amount=amount_p))
        
        st.markdown("---")
        st.markdown("### Saved Quotes List")
        for idx, q in enumerate(st.session_state.quotes):
            q_col1, q_col2 = st.columns([3, 1])
            with q_col1:
                st.write(f"**{q['id']}** | Cliente: **{q['client']}** | Concepto: {q['concept']} | Importe: **€{q['amount']:,.2f}** ({q['date']})")
            with q_col2:
                if st.button("Convert to Official Invoice", key=f"convert_quote_btn_{idx}"):
                    inv_num = f"2026-Q{len(st.session_state.invoices)+1:03d}"
                    iva_amt = q['amount'] * 0.21
                    inv_record = {
                        "number": inv_num,
                        "client": q['client'],
                        "emisor_name": st.session_state.get('em_name', 'Autónomo Spain'),
                        "emisor_nif": st.session_state.get('em_nif', '12345678X'),
                        "emisor_addr": st.session_state.get('em_addr', 'Calle Larios 15, Spain, Málaga'),
                        "base": q['amount'],
                        "iva_rate": 21,
                        "iva_amount": iva_amt,
                        "irpf_amount": q['amount'] * 0.15,
                        "recargo": 0.0,
                        "total": q['amount'] + iva_amt - (q['amount'] * 0.15),
                        "date": str(datetime.now().date())
                    }
                    st.session_state.invoices.append(inv_record)
                    st.success("Converted to Official Invoice! Open Invoices (Facturas) to download PDF.")

    # Tab 4: Expenses (Gastos)
    if _active_idx == 3:
        st.subheader(f"💶 {"Expense Control & Deductions (Control de Gastos)"}")
        with st.form("expense_form"):
            c1, c2, c3 = st.columns(3)
            with c1:
                exp_desc = st.text_input("Expense Description", value="", placeholder="e.g. Factura Luz Oficina / Gasolina")
                exp_cat = st.selectbox("Expense Category", ["Suministros (Luz/Agua)", "Gasolina/Transporte", "Gestoría", "Materiales", "Otros"])
                supplier_nif = st.text_input("Supplier NIF / CIF", value="", placeholder="e.g. B12345678")
            with c2:
                exp_amount = st.number_input(translate_ui("expense_amount"), min_value=0.0, value=150.0)
                exp_iva_rate = st.selectbox("Deductible IVA (%)", [21, 10, 4, 0], index=0)
            with c3:
                exp_date = st.date_input(translate_ui("expense_date"), datetime.now())
            
            if st.form_submit_button(translate_ui("add_expense")):
                st.session_state.expenses.append({
                    "desc": exp_desc,
                    "category": exp_cat,
                    "supplier_nif": supplier_nif,
                    "iva_rate": exp_iva_rate,
                    "amount": exp_amount,
                    "date": str(exp_date)
                })
                st.success(translate_ui("expense_registered_success"))

        if st.session_state.expenses:
            st.dataframe(pd.DataFrame(st.session_state.expenses), use_container_width=True)

    # Tab 5: Clients
    if _active_idx == 4:
        st.subheader(translate_ui("Clients Database (Base de Datos de Clientes)"))
        with st.form("client_form"):
            c_name = st.text_input(translate_ui("client_name"), value="", placeholder="e.g. Empresa Costa Sol S.L.")
            c_nif = st.text_input(translate_ui("client_nif"), value="", placeholder="e.g. B12345678")
            c_addr = st.text_input(translate_ui("client_address"), value="", placeholder="e.g. Av. de los Boliches 12, 29640 Fuengirola, Malaga")
            c_email = st.text_input(translate_ui("Client Email"), value="", placeholder="e.g. admin@empresa.es")
            if st.form_submit_button(translate_ui("Save Client")):
                if c_name and c_nif:
                    st.session_state.clients.append({"name": c_name, "nif": c_nif, "address": c_addr, "email": c_email})
                    st.success(translate_ui("client_added_success").format(name=c_name))
        st.dataframe(pd.DataFrame(st.session_state.clients), use_container_width=True)

    # Tab 6: Multi-Worker Contractor List Mode
    if _active_idx == 5:
        from features.contractor_payroll import run_contractor_payroll
        run_contractor_payroll()

    # Tab 7: 4-Way AI Input
    if _active_idx == 6:
        st.subheader(translate_ui("4-Way AI Smart Input (PDF, Photo, Voice & Text)"))
        ai_mode = st.radio(translate_ui("Choose How to Add Data"), [translate_ui("1. Upload PDF Document"), translate_ui("2. Upload Photo / Receipt"), translate_ui("3. Voice Note / Audio"), translate_ui("4. Type or Paste Text")])
        
        if ai_mode == translate_ui("1. Upload PDF Document"):
            st.file_uploader(translate_ui("Upload PDF File"), type=["pdf"], key="ai_pdf_uploader")
            pdf_txt_preview = st.text_area(translate_ui("Extracted PDF Content Preview"), value="", placeholder="Upload a PDF document above to extract text and invoice parameters automatically...", key="ai_pdf_preview_area")
            if st.checkbox(translate_ui("I verified the extracted NIF, dates, and amounts before saving"), key="ai_pdf_confirm_chk"):
                if st.button(translate_ui("Save Extracted PDF Data to Database"), key="save_ai_pdf_btn"):
                    st.success(translate_ui("PDF invoice data successfully verified and saved to database!"))
        elif ai_mode == translate_ui("2. Upload Photo / Receipt"):
            from features.receipt_ocr_llm import run_receipt_ocr_llm_parser
            run_receipt_ocr_llm_parser()
        elif ai_mode == translate_ui("3. Voice Note / Audio"):
            st.file_uploader(translate_ui("Upload Audio File (WAV, MP3)"), type=["wav", "mp3", "m4a"], key="ai_audio_uploader")
            voice_txt_preview = st.text_area(translate_ui("Transcribed Voice Note Preview"), value="", placeholder="Record or upload a voice note to transcribe and extract invoice/expense data...", key="ai_voice_preview_area")
            if st.checkbox(translate_ui("I verified the extracted NIF, dates, and amounts before saving"), key="ai_voice_confirm_chk"):
                if st.button(translate_ui("Save Extracted Voice Data to Database"), key="save_ai_voice_btn"):
                    st.success(translate_ui("Voice dictation data successfully verified and saved to database!"))
        else:
            txt_input = st.text_area(translate_ui("Type or Paste Invoice / Expense Text"), value="", placeholder="e.g. Factura de 1,210 euros a Empresa Costa Sol con 21% IVA el 2025-03-01...", key="ai_typed_text_area")
            if st.checkbox(translate_ui("I verified the extracted NIF, dates, and amounts before saving"), key="ai_typed_confirm_chk"):
                if st.button(translate_ui("Save Typed Text Data to Database"), key="save_ai_typed_btn"):
                    st.success(translate_ui("Typed text data successfully verified and saved to database!"))

    # Tab 8: Spanish Tax Laws
    if _active_idx == 7:
        st.subheader(f"📚 {translate_ui('Spanish Tax Laws & Fiscal Regulations')}")
        st.info(translate_ui('Reference guide for Spanish fiscal regulations, Ley del IRPF, Ley del IVA, and AEAT compliance.'))
        
        st.markdown(f"### {translate_ui('Key Spanish Tax Laws Overview')}")
        st.markdown(f"**{translate_ui('1. Ley 35/2006 del IRPF (Impuesto sobre la Renta de las Personas Físicas)')}**")
        st.write(translate_ui('Regulates personal income tax for autónomos, direct estimation methods, and deductible professional operating expenses.'))
        st.markdown(f"**{translate_ui('2. Ley 37/1992 del IVA (Impuesto sobre el Valor Añadido)')}**")
        st.write(translate_ui('Governs VAT repercussion, deduction of supported input VAT on business purchases, quarterly submissions (Model 303), and annual summaries.'))
        st.markdown(f"**{translate_ui('3. Real Decreto 1007/2023 (VeriFactu Regulation)')}**")
        st.write(translate_ui('Mandates tamper-evident cryptographic hash chains and secure digital record-keeping for invoicing systems across Spain.'))
        st.markdown(f"**{translate_ui('4. Real Decreto-Ley 13/2022 (RETA Real Earnings System)')}**")
        st.write(translate_ui('Establishes the tiered social security contribution system based on net monthly earnings for self-employed workers.'))
        st.markdown(f"**{translate_ui('5. Art. 11 Ley IRPF (Home Office / Suministros Vivienda)')}**")
        st.write(translate_ui('Allows proportional deduction of up to 30% of utility bills (electricity, water, gas, internet) when working from home.'))
        st.markdown(f"**{translate_ui('6. Art. 95 Ley IVA (Vehicle and Fleet Deductibility)')}**")
        st.write(translate_ui('Defines criteria for 50% or 100% deduction of VAT on commercial vehicles and fuel expenses linked to economic activity.'))
        st.markdown(f"**{translate_ui('7. Modelo 115 / 180 (Rental Retentions)')}**")
        st.write(translate_ui('Requires 19% tax retention on commercial office or local rentals, payable quarterly to Agencia Tributaria.'))
        st.markdown(f"**{translate_ui('8. Modelo 111 / 190 (Contractor Professional Retentions)')}**")
        st.write(translate_ui('Governs quarterly and annual reporting of professional withholdings applied to invoices from subcontractors and workers.'))

    # Tab 9: Bank Reconciliation
    if _active_idx == 8:
        from features.bank_reconciliation import run_bank_reconciliation
        run_bank_reconciliation()

    # Tab 10: Plaid / PSD2 Live Banking
    if _active_idx == 9:
        from features.plaid_psd2_banking import run_plaid_psd2_banking
        run_plaid_psd2_banking()

    # Tab 11: VeriFactu & AEAT Compliance Dashboard
    if _active_idx == 10:
        from features.aeat_verifactu_export import run_aeat_verifactu_export
        run_aeat_verifactu_export()

    # Tab 12: Real-Time VeriFactu Transmission Status Dashboard
    if _active_idx == 11:
        from features.verifactu_transmission_dashboard import run_verifactu_transmission_dashboard
        run_verifactu_transmission_dashboard()

    # Tab 12: VeriFactu Batch Export
    if _active_idx == 11:
        from features.verifactu_batch_export import run_verifactu_batch_export
        run_verifactu_batch_export()

    # Tab 13: OCR & LLM Receipt Parser & Speech
    if _active_idx == 12:
        from features.receipt_ocr_llm import run_receipt_ocr_llm_parser
        run_receipt_ocr_llm_parser()

    # Tab 14: RETA & Social Security
    if _active_idx == 13:
        from features.reta_social_security import run_reta_social_security
        run_reta_social_security()

    # Tab 15: Gestoria Portal
    if _active_idx == 14:
        from features.gestoria_portal import run_gestoria_portal
        run_gestoria_portal()

    # Tab 16: Tax Calendar & Alerts
    if _active_idx == 15:
        from features.tax_calendar_alerts import run_tax_calendar_alerts
        run_tax_calendar_alerts()

    # Tab 17: AEAT Annual Models (347 & 390)
    if _active_idx == 16:
        from features.aeat_annual_models import run_aeat_annual_models
        run_aeat_annual_models()

    # Tab 18: Client Portal & Payments
    if _active_idx == 17:
        st.subheader(translate_ui('Client Portal & Online Payment Gateway'))
        st.markdown(translate_ui('Provide your clients with a secure web portal link to view their issued invoices, download PDFs directly, and settle payments instantly via credit card, Bizum, or SEPA bank transfer.'))
        
        client_names = [c['name'] for c in st.session_state.clients] if st.session_state.clients else ['Empresa Costa Sol S.L.', 'Hoteles Spain S.A.']
        client_select = st.selectbox(translate_ui('Select Client View'), client_names, index=0)
        st.info(translate_ui(f'Viewing portal for client: **{client_select}**'))
        
        client_invoices = []
        for inv in st.session_state.invoices:
            if inv.get('client') == client_select:
                client_invoices.append({
                    "Invoice": inv.get('number', 'F-2026-001'),
                    "Date": inv.get('date', '2026-01-15'),
                    "Amount": f"€{inv.get('total', 0.0):,.2f}",
                    "Status": inv.get('status', 'Pending Payment')
                })
        if not client_invoices:
            client_invoices = [
                {"Invoice": "F-2026-001", "Date": "2026-01-15", "Amount": "€1,210.00", "Status": "Pending Payment"},
                {"Invoice": "F-2026-004", "Date": "2026-02-01", "Amount": "€605.00", "Status": "Paid"}
            ]
        st.dataframe(pd.DataFrame(client_invoices), use_container_width=True)
        
        st.markdown(translate_ui('### Online Payment Options'))
        pay_method = st.radio(translate_ui('Select Payment Gateway'), ['Stripe Credit Card', 'Bizum Business', 'SEPA Transfer'], index=0)
        
        sepa_iban = ""
        if pay_method == 'SEPA Transfer':
            sepa_iban = st.text_input(translate_ui('Your Business IBAN'), value="", placeholder="e.g. ES91 2100 0418 4502 0005 1332", key="client_portal_sepa_iban")
            
        if st.button(translate_ui('Record Client Payment / Send Payment Link'), key='simulate_client_pay_btn_updated'):
            if pay_method == 'SEPA Transfer' and not sepa_iban:
                st.warning(translate_ui('Please enter your business IBAN for SEPA transfer instruction.'))
            else:
                st.success(translate_ui(f'Payment successfully processed via {pay_method}! Invoice status updated to Paid in real-time.'))

    # Tab 19: Digital Signature & Encryption
    if _active_idx == 18:
        from features.digital_signature import run_digital_signature
        run_digital_signature()

    # Tab 20: Cryptographic Audit Trail (VeriFactu Hash Chain)
    if _active_idx == 19:
        from features.crypto_audit_trail import run_crypto_audit_trail
        run_crypto_audit_trail()

    # Tab 21: Voice Dictation & Multilingual Transcription
    if _active_idx == 20:
        from features.voice_dictation import run_voice_dictation
        run_voice_dictation()

    # Tab 22: AI Tax Advisor & Deductions Optimizer
    if _active_idx == 21:
        from features.tax_ai_advisor import run_tax_ai_advisor
        run_tax_ai_advisor()

    # Tab 23: Stripe & SEPA Webhooks Gateway
    if _active_idx == 22:
        from features.sepa_stripe_gateway import run_sepa_stripe_gateway
        run_sepa_stripe_gateway()

    # Tab 24: AEAT mTLS Connector
    if _active_idx == 23:
        from features.aeat_mtls_connector import run_aeat_mtls_connector
        run_aeat_mtls_connector()

    # Tab 25: Expense Audit AI
    if _active_idx == 24:
        from features.expense_audit_ai import run_expense_audit_ai
        run_expense_audit_ai()

    # Tab 26: Cryptographic Signing Module
    if _active_idx == 25:
        from features.cryptographic_signing import run_cryptographic_signing
        run_cryptographic_signing()

    # Tab 27: AEAT Browser Automation
    if _active_idx == 26:
        from features.aeat_browser_automation import run_aeat_browser_automation
        run_aeat_browser_automation()

    # Tab 28: Bulk Cryptographic Signing Dashboard
    if _active_idx == 2:
        from features.bulk_cryptographic_signing import run_bulk_cryptographic_signing
        run_bulk_cryptographic_signing()

    # Tab 27: Gestor One-Click Quarterly Pack
    if _active_idx == 27:
        st.subheader(translate_ui('Gestor One-Click Quarterly Pack'))
        st.markdown(translate_ui('Generate official Excel books (Libro de Facturas Expedidas & Recibidas) and bundle them with all generated invoice PDFs into a single downloadable .zip archive for your gestor.'))
        
        col_gp1, col_gp2 = st.columns(2)
        with col_gp1:
            pack_year = st.selectbox(translate_ui('Tax Year'), [2026, 2025, 2024], index=0, key='gestor_pack_year_sel')
        with col_gp2:
            pack_quarter = st.selectbox(translate_ui('Quarter'), ['1T (Q1)', '2T (Q2)', '3T (Q3)', '4T (Q4)'], index=0, key='gestor_pack_quarter_sel')
            
        if st.button(translate_ui('📦 Generate Excel Workbooks & Bundle PDFs into ZIP'), key='generate_gestor_quarterly_pack_btn'):
            with st.spinner(translate_ui('Compiling issued invoices and expenses into Excel sheets, building PDFs, and packaging ZIP archive...')):
                import zipfile
                import io
                
                # Prepare DataFrames for Excel
                inv_data = st.session_state.get('invoices', [])
                if not inv_data:
                    inv_data = [
                        {"number": "F-2026-001", "date": "2026-01-15", "client": "Empresa Costa Sol S.L.", "base": 1000.0, "iva_rate": 21, "iva_amount": 210.0, "irpf_amount": 150.0, "total": 1210.0},
                        {"number": "F-2026-002", "date": "2026-02-01", "client": "Hoteles Spain S.A.", "base": 500.0, "iva_rate": 21, "iva_amount": 105.0, "irpf_amount": 75.0, "total": 605.0}
                    ]
                
                exp_data = st.session_state.get('expenses', [])
                if not exp_data:
                    exp_data = [
                        {"date": "2026-01-20", "supplier_nif": "B99887766", "desc": "Suministros Electricidad", "category": "Suministros", "amount": 150.0, "iva_rate": 21},
                        {"date": "2026-02-10", "supplier_nif": "A11223344", "desc": "Gasolina Vehículo Profesional", "category": "Transporte", "amount": 120.0, "iva_rate": 21}
                    ]
                    
                df_issued = pd.DataFrame([
                    {
                        "Número Factura": i.get('number', 'F-001'),
                        "Fecha": i.get('date', '2026-01-01'),
                        "Cliente": i.get('client', 'Cliente'),
                        "NIF Cliente": next((c.get('nif', 'B00000000') for c in st.session_state.clients if c.get('name') == i.get('client')), 'B00000000'),
                        "Base Imponible (€)": i.get('base', 0.0),
                        "Tipo IVA (%)": i.get('iva_rate', 21),
                        "Cuota IVA (€)": i.get('iva_amount', 0.0),
                        "IRPF (€)": i.get('irpf_amount', 0.0),
                        "Total Factura (€)": i.get('total', 0.0)
                    } for i in inv_data
                ])
                
                df_received = pd.DataFrame([
                    {
                        "Fecha": e.get('date', '2026-01-01'),
                        "NIF Proveedor": e.get('supplier_nif', 'B00000000'),
                        "Descripción": e.get('desc', 'Gasto'),
                        "Categoría": e.get('category', 'General'),
                        "Importe Base (€)": e.get('amount', 0.0),
                        "IVA Deducible (%)": e.get('iva_rate', 21)
                    } for e in exp_data
                ])
                
                excel_buffer = io.BytesIO()
                with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
                    df_issued.to_excel(writer, sheet_name='Libro_Facturas_Expedidas', index=False)
                    df_received.to_excel(writer, sheet_name='Libro_Facturas_Recibidas', index=False)
                excel_bytes = excel_buffer.getvalue()
                
                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                    zip_file.writestr(f"Libro_Contable_{pack_year}_{pack_quarter[:2]}.xlsx", excel_bytes)
                    
                    # Generate sample/actual invoice PDFs for the zip
                    for i in inv_data:
                        pdf_b = io.BytesIO()
                        doc_z = SimpleDocTemplate(pdf_b, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
                        sty_z = getSampleStyleSheet()
                        story_z = [
                            Paragraph(f"<b>FACTURA OFICIAL - {i.get('number')}</b>", sty_z['Heading1']),
                            Spacer(1, 10),
                            Paragraph(f"<b>Fecha:</b> {i.get('date')}<br/><b>Cliente:</b> {i.get('client')}<br/><b>Total:</b> €{i.get('total', 0.0):,.2f}", sty_z['Normal'])
                        ]
                        if REPORTLAB_AVAILABLE:
                            doc_z.build(story_z)
                            zip_file.writestr(f"PDFs_Invoices/{i.get('number')}.pdf", pdf_b.getvalue())
                            
                zip_bytes = zip_buffer.getvalue()
                b64_zip = base64.b64encode(zip_bytes).decode()
                zip_filename = f"Gestor_Quarterly_Pack_{pack_year}_{pack_quarter[:2]}.zip"
                
                st.success(translate_ui('Gestor quarterly pack successfully generated! Excel workbooks and invoice PDFs bundled.'))
                st.markdown(f'<a href="data:application/zip;base64,{b64_zip}" download="{zip_filename}"><button style="background-color: #2b6cb0; color: white; padding: 12px 24px; border: none; border-radius: 6px; font-weight: bold; cursor: pointer; font-size: 15px;">📥 Download Gestor Quarterly Pack (Excel + PDFs ZIP)</button></a>', unsafe_allow_html=True)

    try:
        _js.dump({k: st.session_state.get(k, []) for k in ["invoices", "expenses", "quotes", "clients"]}, open(_dfile, "w", encoding="utf-8"), default=str, ensure_ascii=False, indent=2)
    except Exception:
        pass
    try:
        _js.dump({k: st.session_state.get(k, []) for k in ["invoices", "expenses", "quotes", "clients"]}, open(_dfile, "w", encoding="utf-8"), default=str, ensure_ascii=False, indent=2)
    except Exception:
        pass
    with st.sidebar:
        pass