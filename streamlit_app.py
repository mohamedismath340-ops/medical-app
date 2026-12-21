from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(layout="wide", initial_sidebar_state="collapsed")

# CSS with extra dark and bold labels
st.markdown(
    """
<style>
    header[data-testid="stHeader"] { display: none !important; }
    footer { display: none !important; }
    .block-container {
        padding-top: 0.5rem !important;
        padding-bottom: 0.5rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
        max-width: 100% !important;
        width: 100% !important;
    }
    hr { display: none !important; }
    div[data-testid="stVerticalBlock"] > div { gap: 0.4rem !important; }
    
    /* Ultra Dark & Bold Labels */
    .stTextInput label, .stSelectbox label, .stNumberInput label, .stDateInput label {
        font-size: 1.2rem !important;
        font-weight: 900 !important;
        line-height: 1.4 !important;
        color: #000000 !important;
        margin-bottom: 0.2rem !important;
    }
    
    /* Ultra Large Input Boxes */
    .stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"], .stDateInput input {
        min-height: 2.8rem !important;
        height: 2.8rem !important;
        font-size: 1.2rem !important;
        font-weight: 700 !important;
        padding: 0.4rem 0.8rem !important;
        border: 2px solid #64748b !important;
        border-radius: 6px !important;
        color: #0f172a !important;
        background-color: #ffffff !important;
    }
    
    /* Top Navigation Bar */
    .top-nav { background: #0e2a44; padding: 10px 14px; border-radius: 6px; margin-bottom: 12px; }
    .top-nav .stButton button {
        padding: 0.5rem 0.8rem !important;
        min-height: 3rem !important;
        font-size: 1.1rem !important;
        font-weight: 800 !important;
        border-radius: 6px !important;
    }
    
    /* Headers & Boxes */
    .form-header {
        font-weight: 900;
        font-size: 1.3rem;
        padding-bottom: 6px;
        margin-bottom: 10px;
        color: #0e2a44;
        border-bottom: 2.5px solid #94a3b8;
    }
    .pur-title { font-weight: 900; font-size: 1.5rem; color: #1e293b; text-align: center; margin-bottom: 12px; }
    .pur-section-title { font-weight: 800; font-size: 1.2rem; color: #0f172a; background: #e2e8f0; padding: 8px 12px; border-radius: 6px; margin
