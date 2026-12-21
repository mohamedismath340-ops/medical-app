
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
    .pur-section-title { font-weight: 800; font-size: 1.2rem; color: #0f172a; background: #e2e8f0; padding: 8px 12px; border-radius: 6px; margin: 12px 0 8px 0; }
    .summary-box {
        background-color: #004494;
        color: white;
        padding: 14px 18px;
        border-radius: 6px;
        margin: 10px 0;
        font-weight: 800;
        font-size: 1.25rem;
        text-align: center;
    }
    
    /* Table Text Size */
    [data-testid="stDataFrame"] {
        font-size: 1.15rem !important;
    }
    
    /* Bottom F-Key Bar */
    .f-bar { background: #0f172a; padding: 10px; border-radius: 6px; margin-top: 14px; }
    .f-btn button {
        width: 100%; border: none !important; color: white !important; font-weight: 800 !important;
        font-size: 1rem !important; line-height: 1.4 !important; padding: 0.6rem 0.4rem !important;
        min-height: 3.5rem !important; border-radius: 6px !important;
    }
    .f1 button { background-color: #1d4ed8 !important; }
    .f2 button { background-color: #b91c1c !important; }
    .f7 button { background-color: #7e22ce !important; }
    .f8 button { background-color: #0f766e !important; }
    .f10 button { background-color: #4338ca !important; }
    .f12 button { background-color: #334155 !important; }
</style>
""",
    unsafe_allow_html=True,
)

# --- Session State Setup ---
if "page" not in st.session_state:
    st.session_state.page = "Purchase"
if "purchase_items" not in st.session_state:
    st.session_state.purchase_items = []
if "sales_items" not in st.session_state:
    st.session_state.sales_items = []
if "saved_bills" not in st.session_state:
    st.session_state.saved_bills = []

# --- Top Navigation Bar ---
st.markdown('<div class="top-nav">', unsafe_allow_html=True)
nav_cols = st.columns(4)
with nav_cols[0]:
    if st.button("🏠 Sales", use_container_width=True, type="primary" if st.session_state.page == "Sales" else "secondary"):
        st.session_state.page = "Sales"
        st.rerun()
with nav_cols[1]:
    if st.button("📦 Purchase", use_container_width=True, type="primary" if st.session_state.page == "Purchase" else "secondary"):
        st.session_state.page = "Purchase"
        st.rerun()
with nav_cols[2]:
    if st.button("💊 Stock", use_container_width=True, type="primary" if st.session_state.page == "Stock" else "secondary"):
        st.session_state.page = "Stock"
        st.rerun()
with nav_cols[3]:
    if st.button("📊 Reports", use_container_width=True, type="primary" if st.session_state.page == "Reports" else "secondary"):
        st.session_state.page = "Reports"
        st.rerun()
st.markdown("</div>", unsafe_allow_html=True)


# --- PAGE 1: SALES ---
if st.session_state.page == "Sales":
    st.markdown('<div class="pur-title">MEDICAL SALES BILLING</div>', unsafe_allow_html=True)

    st.markdown('<div class="pur-section-title">1. Customer Details</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        cust_name = st.text_input("Customer Name", placeholder="Walk-in Customer")
    with c2:
        bill_no = st.text_input("Bill No", placeholder="BILL-001")
    with c3:
        bill_date = st.date_input("Bill Date", value=datetime.today())

    st.markdown('<div class="pur-section-title">2. Add Medicine to Bill</div>', unsafe_allow_html=True)
    i1, i2, i3, i4 = st.columns([3, 1.5, 1.5, 1.5])
    with i1:
        s_med = st.text_input("Medicine Name", placeholder="e.g. Dolo 650", key="s_med")
    with i2:
        s_qty = st.number_input("Qty", min_value=1, value=1, step=1, key="s_qty")
    with i3:
        s_rate = st.number_input("Price (₹)", min_value=0.0, value=0.0, step=1.0, key="s_rate")
    with i4:
        st.write("")
        st.write("")
        if st.button("➕ Add to Bill", use_container_width=True):
            if s_med
            
