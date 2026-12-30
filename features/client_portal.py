from features.multi_language import translate_ui
import streamlit as st
import pandas as pd

def run_client_portal():
    st.subheader(translate_ui('Client Portal & Online Payment Gateway'))
    st.markdown(translate_ui('Provide your clients with a secure web portal link to view their issued invoices, download PDFs directly, and settle payments instantly via credit card, Bizum, or SEPA bank transfer.'))
    
    client_select = st.selectbox(translate_ui('Select Client View'), ['Empresa Costa Sol S.L.', 'Hoteles Spain S.A.'], index=0)
    st.info(translate_ui(f'Viewing portal for client: **{client_select}**'))
    
    client_invoices = [
        {"Invoice": "F-2025-001", "Date": "2025-01-15", "Amount": "€1,210.00", "Status": "Pending Payment"},
        {"Invoice": "F-2025-004", "Date": "2025-02-01", "Amount": "€605.00", "Status": "Paid"}
    ]
    st.dataframe(pd.DataFrame(client_invoices), use_container_width=True)
    
    st.markdown(translate_ui('### Online Payment Options'))
    pay_method = st.radio(translate_ui('Select Payment Gateway'), ['Stripe Credit Card', 'Bizum Business', 'SEPA Transfer'], index=0)
    if st.button(translate_ui('Simulate Secure Client Payment'), key='simulate_client_pay_btn'):
        st.success(translate_ui(f'Payment successfully processed via {pay_method}! Invoice status updated to Paid in real-time.'))
