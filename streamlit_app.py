import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import urllib.parse

# Page Config - Wide layout
st.set_page_config(page_title="Medical Shop POS System", layout="wide")

# Exact Zoom & Compact Desktop POS Styling
st.markdown("""
<style>
    /* Hide extra Streamlit top space */
    header[data-testid="stHeader"] { height: 0rem; visibility: hidden; }
    .block-container {
        padding-top: 0.4rem !important;
        padding-bottom: 0.4rem !important;
        padding-left: 0.8rem !important;
        padding-right: 0.8rem !important;
        max-width: 100% !important;
    }
    /* Make everything compact like desktop software */
    html, body, [class*="css"] {
        font-size: 11px !important;
    }
    div[data-testid="stVerticalBlock"] > div {
        gap: 0.25rem !important;
    }
    .stButton > button {
        width: 100%;
        padding: 0.15rem 0.2rem !important;
        font-size: 11px !important;
        font-weight: 600 !important;
        height: 26px !important;
        border-radius: 3px !important;
    }
    /* Compact text inputs & selectboxes */
    .stTextInput input, .stNumberInput input, .stSelectbox select {
        padding: 2px 6px !important;
        height: 24px !important;
        font-size: 11px !important;
    }
    div[data-baseweb="input"], div[data-baseweb="select"] > div {
        min-height: 24px !important;
    }
    label {
        font-size: 10px !important;
        margin-bottom: 0px !important;
        line-height: 1 !important;
    }
    .top-bar {
        background-color: #1f3b5c;
        color: white;
        padding: 4px 10px;
        border-radius: 3px;
        font-size: 11px;
        margin-bottom: 3px;
    }
    .alert-bar {
        background-color: #f8d7da;
        color: #721c24;
        padding: 3px 10px;
        border-radius: 3px;
        font-size: 11px;
        font-weight: bold;
        text-align: center;
        margin-bottom: 5px;
    }
    .summary-bar {
        background-color: #0b2d5b;
        color: white;
        padding: 6px 10px;
        border-radius: 3px;
        margin: 5px 0;
        font-size: 12px;
    }
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION STATE ----------------
if "shop" not in st.session_state:
    st.session_state.shop = {"name": "My Medical Shop", "phone": "9876543210", "gst": "33XXXXX0000X1Z5"}
if "medicines" not in st.session_state:
    st.session_state.medicines = [
        {"name": "Paracetamol 500mg", "schedule": "General", "rack": "R1", "batch": "B101", "expiry": "12/2027", "rate": 10.50, "stock": 90},
        {"name": "Amoxicillin 500mg", "schedule": "H", "rack": "R2", "batch": "A204", "expiry": "08/2027", "rate": 45.00, "stock": 50},
        {"name": "Azithromycin 500mg", "schedule": "H1", "rack": "R3", "batch": "Z309", "expiry": "05/2027", "rate": 120.00, "stock": 30},
    ]
if "cart" not in st.session_state: st.session_state.
