from features.multi_language import translate_ui
import streamlit as st
from features.multi_language import translate_ui

def run_ai_app_guide():
    st.subheader(translate_ui('AI App Guide & Assistant'))
    st.markdown(translate_ui('Welcome to your AI App Guide! Ask any question about how to use this application, such as how to generate invoices, submit AEAT models, reconcile bank statements, or manage workers.'))
    app_features_knowledge = 'Here is the complete knowledge base of available modules in this application:\n1. Overview & Modelo 303/130: Summary dashboard, VAT calculations, and quarterly tax submissions.\n2. Invoices & Calculator: Create, edit, and calculate professional Spanish invoices with IRPF and IVA.\n3. Quotes: Generate commercial quotations and estimates for clients.\n4. Expenses & RETA Modelo 115: Track deductible business expenses, social security RETA contributions, and rental retentions.\n5. Client Database: Manage customer details, NIF/CIF, addresses, and contact info.\n6. Multi-Worker Contractor Mode: Handle multiple workers, payroll notes, and contractor disbursements.\n7. 4-Way AI Input: Smart receipt OCR and LLM invoice extraction via 4 different methods.\n8. Bank Reconciliation CSV/OFX: Import bank feeds and reconcile transactions against registered invoices/expenses.\n9. Quarterly Dossier PDF: Compile official reports and tax dossiers into a single PDF.\n10. Gestor PIN Portal: Secure portal access and digital signature integration for gestor communications.\n11. Private Spanish Tax Laws: Reference guide for Spanish fiscal regulations and AEAT compliance.'
    user_query = st.text_input(translate_ui('Ask a question about the app or features:'), placeholder=translate_ui('e.g., How do I reconcile bank statements? / ਬੈਂਕ ਸਟੇਟਮੈਂਟਾਂ ਕਿਵੇਂ ਮਿਲਾਉਂਦੇ ਹਨ?'))
    if user_query:
        q_lower = user_query.lower()
        is_punjabi = any((ord(c) >= 2560 and ord(c) <= 2687 for c in user_query))
        is_spanish = any((w in q_lower for w in ['como', 'factura', 'modelo', 'banco', 'cliente', 'gestor', 'iva']))
        known_keywords = ['overview', '303', '130', 'invoice', 'factura', 'quote', 'presupuesto', 'expense', 'gasto', 'reta', '115', 'client', 'cliente', 'worker', 'trabajador', 'ai', 'ocr', 'bank', 'banco', 'reconciliation', 'reconciliacion', 'csv', 'ofx', 'dossier', 'pdf', 'gestor', 'pin', 'signature', 'firma', 'law', 'ley', 'tax', 'ਬੈਂਕ', 'ਇਨਵਾਇਸ', 'ਖਰਚਾ', 'ਟੈਕਸ', 'ਗ੍ਰਾਹਕ']
        is_known = any((kw in q_lower for kw in known_keywords))
        if not is_known:
            if is_punjabi:
                st.warning(translate_ui('ਮੁਆਫ਼ ਕਰਨਾ, ਇਹ ਫੀਚਰ ਇਸ ਐਪ ਵਿੱਚ ਮੌਜੂਦ ਨਹੀਂ ਹੈ। ਅਸੀਂ ਸਿਰਫ਼ ਇਸ ਐਪ ਦੇ ਮੌਜੂਦਾ ਮੌਡਿਊਲ (ਜਿਵੇਂ ਕਿ ਇਨਵਾਇਸ, ਮਾਡਲ 303/130, ਬੈਂਕ ਰੀਕਨਸੀਲੀਏਸ਼ਨ, ਕਲਾਇੰਟ ਡਾਟਾਬੇਸ ਆਦਿ) ਬਾਰੇ ਹੀ ਮਾਰਗਦਰਸ਼ਨ ਕਰ ਸਕਦੇ ਹਾਂ।'))
            elif is_spanish:
                st.warning(translate_ui('Lo siento, esta característica no está disponible actualmente en la aplicación. Solo podemos guiarle sobre las funciones existentes en la app (Inversiones, Facturas, Modelos AEAT, Bancos, etc.).'))
            else:
                st.warning(translate_ui("I'm sorry, but that feature is not currently available in this app. Please ask questions related to the existing tabs like Invoices, Modelo 303/130, Bank Reconciliation, or Client Database."))
        elif is_punjabi:
            st.success(translate_ui("ਤੁਸੀਂ ਆਪਣੇ ਸਵਾਲ ਲਈ ਬਿਲਕੁਲ ਸਹੀ ਜਗ੍ਹਾ 'ਤੇ ਹੋ! ਇਸ ਐਪ ਵਿੱਚ ਹੇਠ ਲਿਖੇ ਟੈਬ ਉਪਲਬਧ ਹਨ:\n\n1. **Overview & Modelo 303/130**: ਆਪਣੇ ਤਿਮਾਹੀ ਟੈਕਸ ਅਤੇ 303/130 ਮਾਡਲ ਦੇਖਣ ਲਈ।\n2. **Invoices & Calculator**: ਨਵੀਆਂ ਇਨਵਾਇਸ ਬਣਾਉਣ ਅਤੇ IVA/IRPF ਕੈਲਕੁਲੇਟ ਕਰਨ ਲਈ।\n3. **Bank Reconciliation CSV/OFX**: ਬੈਂਕ ਸਟੇਟਮੈਂਟ ਅੱਪਲੋਡ ਕਰਕੇ ਇਨਵਾਇਸਾਂ ਨਾਲ ਮਿਲਾਉਣ ਲਈ।\n4. **Client Database**: ਗ੍ਰਾਹਕਾਂ ਦੇ ਨਾਮ ਅਤੇ NIF ਸੁਰੱਖਿਅਤ ਕਰਨ ਲਈ।\n\nਕਿਰਪਾ ਕਰਕੇ ਉੱਪਰ ਦਿੱਤੇ ਸਬੰਧਤ ਟੈਬ 'ਤੇ ਕਲิก ਕਰੋ ਜੀ।"))
        elif is_spanish:
            st.success(translate_ui('¡Claro que sí! Aquí tiene los pasos según las pestañas de la aplicación:\n\n- Para crear facturas, vaya a la pestaña **Invoices & Calculator**.\n- Para declaraciones trimestrales, use **Overview & Modelo 303/130**.\n- Para conciliar extractos bancarios, use **Bank Reconciliation CSV/OFX**.\n- Para la gestión de clientes, use **Client Database**.\n\nSi necesita realizar otra acción no listada, recuerde que solo disponemos de las herramientas integradas en la app.'))
        else:
            st.success(translate_ui('Here is the step-by-step guidance based on your request:\n\n- **Invoices & Calculator**: Navigate here to create and calculate professional invoices.\n- **Overview & Modelo 303/130**: Use this for VAT and income tax summary submissions.\n- **Bank Reconciliation CSV/OFX**: Import bank statements to match with invoices and expenses.\n- **Client Database**: Manage your client records and NIF/CIF information.\n\nPlease select the corresponding tab in the main navigation menu to proceed.'))
        with st.expander(translate_ui('View Full App Knowledge Base')):
            st.text(app_features_knowledge)