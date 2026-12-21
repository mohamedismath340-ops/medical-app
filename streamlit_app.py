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

# Session state for items table
if "items" not in st.session_state:
    st.session_state.items = []

# Top Navigation Bar
st.markdown('<div class="top-nav">', unsafe_allow_html=True)
nav_cols = st.columns(4)
with nav_cols[0]:
    st.button("🏠 Sales", use_container_width=True)
with nav_cols[1]:
    st.button("📦 Purchase", use_container_width=True)
with nav_cols[2]:
    st.button("💊 Stock", use_container_width=True)
with nav_cols[3]:
    st.button("📊 Reports", use_container_width=True)
st.markdown("</div>", unsafe_allow_html=True)

# Title
st.markdown('<div class="pur-title">MEDICAL PURCHASE ENTRY</div>', unsafe_allow_html=True)

# Supplier & Invoice Details
st.markdown('<div class="pur-section-title">1. Invoice Details</div>', unsafe_allow_html=True)
c1, c2, c3 = st.columns(3)
with c1:
    supplier = st.text_input("Supplier Name", placeholder="Enter supplier name")
with c2:
    inv_no = st.text_input("Invoice No", placeholder="INV-001")
with c3:
    inv_date = st.date_input("Invoice Date", value=datetime.today())

# Item Entry
st.markdown('<div class="pur-section-title">2. Add Medicine Item</div>', unsafe_allow_html=True)
i1, i2, i3, i4 = st.columns([3, 1.5, 1.5, 1.5])
with i1:
    med_name = st.text_input("Medicine Name", placeholder="e.g. Paracetamol 500mg")
with i2:
    qty = st.number_input("Qty", min_value=1, value=1, step=1)
with i3:
    rate = st.number_input("Rate (₹)", min_value=0.0, value=0.0, step=1.0)
with i4:
    st.write("")
    st.write("")
    if st.button("➕ Add Item", use_container_width=True):
        if med_name:
            st.session_state.items.append({
                "Medicine": med_name,
                "Qty": qty,
                "Rate": rate,
                "Total": round(qty * rate, 2)
            })
        else:
            st.warning("Medicine name enter pannunga")

# Table Display
st.markdown('<div class="form-header">Item List</div>', unsafe_allow_html=True)
if st.session_state.items:
    df = pd.DataFrame(st.session_state.items)
    st.dataframe(df, use_container_width=True, hide_index=True)
    grand_total = df["Total"].sum()
else:
    st.info("Innum items add pannala. Mela irukka box-la medicine add pannunga.")
    grand_total = 0.0

# Summary Box
st.markdown(
    f'<div class="summary-box">Total Items: {len(st.session_state.items)} &nbsp;|&nbsp; Grand Total: ₹ {grand_total:,.2f}</div>',
    unsafe_allow_html=True,
)

# Bottom F-Key Bar
st.markdown('<div class="f-bar">', unsafe_allow_html=True)
fcols = st.columns(6)
with fcols[0]:
    st.markdown('<div class="f-btn f1">', unsafe_allow_html=True)
    st.button("F1 Help", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
with fcols[1]:
    st.markdown('<div class="f-btn f2">', unsafe_allow_html=True)
    if st.button("F2 Clear", use_container_width=True):
        st.session_state.items = []
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
with fcols[2]:
    st.markdown('<div class="f-btn f7">', unsafe_allow_html=True)
    st.button("F7 Discount", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
with fcols[3]:
    st.markdown('<div class="f-btn f8">', unsafe_allow_html=True)
    st.button("F8 Print", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
with fcols[4]:
    st.markdown('<div class="f-btn f10">', unsafe_allow_html=True)
    if st.button("F10 Save", use_container_width=True):
        st.success("Bill saved!")
    st.markdown("</div>", unsafe_allow_html=True)
with fcols[5]:
    st.markdown('<div class="f-btn f12">', unsafe_allow_html=True)
    st.button("F12 Exit", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)
