from features.multi_language import translate_ui
import streamlit as st
from features.core_facturas import run_facturas_espana as run_core_facturas

def run_facturas_espana():
    st.markdown(
        """
        <style>
        @media (max-width: 768px) {
            .stButton > button, .stDownloadButton > button, div.stButton > button {
                min-height: 46px !important;
                width: 100% !important;
                font-size: 16px !important;
                margin-bottom: 8px !important;
            }
            .stTextInput input, .stNumberInput input, .stSelectbox select, .stTextArea textarea {
                font-size: 16px !important;
                min-height: 44px !important;
            }
            div[data-testid="column"] {
                width: 100% !important;
                flex: 100% !important;
                min-width: 100% !important;
                margin-bottom: 10px !important;
            }
            .stDataFrame, div[data-testid="stTable"] {
                width: 100% !important;
                overflow-x: auto !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    run_core_facturas()

def run_facturas_espana():
    st.markdown(
        """
        <style>
        @media (max-width: 768px) {
            .stButton > button, .stDownloadButton > button, div.stButton > button {
                min-height: 46px !important;
                width: 100% !important;
                font-size: 16px !important;
                margin-bottom: 8px !important;
            }
            .stTextInput input, .stNumberInput input, .stSelectbox select, .stTextArea textarea {
                font-size: 16px !important;
                min-height: 44px !important;
            }
            div[data-testid="column"] {
                width: 100% !important;
                flex: 100% !important;
                min-width: 100% !important;
                margin-bottom: 10px !important;
            }
            .stDataFrame, div[data-testid="stTable"] {
                width: 100% !important;
                overflow-x: auto !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    run_core_facturas()