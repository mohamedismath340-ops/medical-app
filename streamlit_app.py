import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import urllib.parse

st.set_page_config(page_title="Medical Shop POS System", layout="wide")

st.markdown("""
<style>
    header[data-testid="stHeader"] { height: 0rem; visibility: hidden; }
    .block-container {
        padding-top: 0.35rem !important;
        padding-bottom: 0.35rem !important;
        padding-left: 0.6rem !important;
        padding-right: 0.6rem !important;
        max-width: 100% !important;
    }
    html, body, [class*="css"] { font-size: 11px !important; }
    div[data-testid="stVerticalBlock"] > div { gap: 0.22rem !important; }
    .stButton > button {
        width: 100%;
        padding: 0.12rem 0.2rem !important;
        font-size: 11px !important;
        font-weight: 600 !important;
        height: 26px !important;
        border-radius: 3px !important;
    }
    .stTextInput input, .stNumberInput input, .stSelectbox select {
        padding: 2px 6px !important;
        height: 24px !important;
        font-size: 11px !important;
    }
    div[data-baseweb="input"], div[data-baseweb="select"] > div { min-height: 24px !important; }
    label { font-size: 10px !important; margin-bottom: 0px !important; line-height: 1 !important; }
    .top-bar {
        background-color: #1f3b5c; color: white; padding: 4px 10px;
        border-radius: 3px; font-size: 11px; margin-bottom: 2px;
    }
    .alert-bar {
        background-color: #f8d7da; color: #721c24; padding: 3px 10px;
        border-radius: 3px; font-size: 11px; font-weight: bold;
        text-align: center; margin-bottom: 4px;
    }
</style>
""", unsafe_allow_html=True)

# FRESH INITIALIZATION
if "shop" not in st.session_state:
    st.session_state.shop = {"name": "New Medical Shop", "phone": "", "gst": ""}

if "medicines" not in st.session_state:
    st.session_state.medicines = [
        {"name": "Paracetamol 500mg", "schedule": "General", "rack": "R1", "batch": "B101", "expiry": "12/2028", "rate": 10.0, "stock": 100},
        {"name": "Amoxicillin 500mg", "schedule": "H", "rack": "R2", "batch": "A101", "expiry": "06/2028", "rate": 25.0, "stock": 50},
    ]

if "cart" not in st.session_state: st.session_state.cart = []
if "hold_cart" not in st.session_state: st.session_state.hold_cart = []
if "wanted_cart" not in st.session_state: st.session_state.wanted_cart = []
if "bill_no" not in st.session_state: st.session_state.bill_no = 1
if "active_tab" not in st.session_state: st.session_state.active_tab = "POS / New Sale"
if "sales" not in st.session_state: st.session_state.sales = []
if "returns" not in st.session_state: st.session_state.returns = []
if "purchases" not in st.session_state: st.session_state.purchases = []
if "h1" not in st.session_state: st.session_state.h1 = []
if "customers" not in st.session_state: st.session_state.customers = []
if "daily_cash" not in st.session_state: st.session_state.daily_cash = []

# TOP STATUS
total_sales = sum(s["Total"] for s in st.session_state.sales)
cash_sales = sum(s["Total"] for s in st.session_state.sales if s["Payment"] == "Cash")
upi_sales = sum(s["Total"] for s in st.session_state.sales if s["Payment"] == "UPI")
credit_sales = sum(s["Total"] for s in st.session_state.sales if s["Payment"] == "Credit")

st.markdown(f"""
<div class="top-bar">
    <b>Today Sales:</b> ₹{total_sales:.2f} &nbsp;|&nbsp;
    <b>Cash:</b> ₹{cash_sales:.2f} &nbsp;|&nbsp;
    <b>UPI:</b> ₹{upi_sales:.2f} &nbsp;|&nbsp;
    <b>Credit:</b> ₹{credit_sales:.2f}
</div>
""", unsafe_allow_html=True)

# NAVIGATION
row1 = ["POS / New Sale", "Returns", "Purchase", "Products Master", "Wanted List", "Daily Cash"]
cols1 = st.columns(len(row1))
for i, tab in enumerate(row1):
    if cols1[i].button(tab, type="primary" if st.session_state.active_tab == tab else "secondary"):
        st.session_state.active_tab = tab
        st.rerun()

# POS / NEW SALE
if st.session_state.active_tab == "POS / New Sale":
    left_col, right_col = st.columns([1.2, 2.8])

    with left_col:
        st.markdown("**New Sale**")
        c1, c2 = st.columns(2)
        bill_no_input = c1.text_input("Bill No:", value=str(st.session_state.bill_no))
        bill_date = c2.text_input("Bill Date:", value=datetime.now().strftime("%Y-%m-%d"))

        cust_name = st.text_input("Customer Name:")
        mobile = st.text_input("Mobile:")

        # ENTER KEY SUPPORT FORM
        with st.form("pos_form", clear_on_submit=True):
            med_names = [m["name"] for m in st.session_state.medicines]
            sel_drug = st.selectbox("Select Drug:", med_names)
            med = next(m for m in st.session_state.medicines if m["name"] == sel_drug)

            qty = st.number_input("Qty:", min_value=1, value=1)
            rate = st.number_input("Rate (₹):", value=float(med["rate"]), format="%.2f")

            # Exact math
            line_total = qty * rate
            st.write(f"**Total Amount: ₹{line_total:.2f}**")

            add_btn = st.form_submit_button("Add Item (Enter)", type="primary")

            if add_btn:
                if med["stock"] < qty:
                    st.error("Insufficient Stock!")
                else:
                    st.session_state.cart.append({
                        "S.No": len(st.session_state.cart) + 1,
                        "Drug Name": med["name"],
                        "Batch": med["batch"],
                        "Qty": qty,
                        "Rate": rate,
                        "Amount": line_total
                    })

    with right_col:
        display_cols = ["S.No", "Drug Name", "Batch", "Qty", "Rate", "Amount"]
        df_cart = pd.DataFrame(st.session_state.cart)[display_cols] if st.session_state.cart else pd.DataFrame(columns=display_cols)
        st.dataframe(df_cart, use_container_width=True, hide_index=True)

        cart_total = sum(item["Amount"] for item in st.session_state.cart)
        st.subheader(f"Grand Total: ₹{cart_total:.2f}")

        pay_mode = st.radio("Payment Mode:", ["Cash", "UPI", "Credit"], horizontal=True)

        if st.button("F12 Complete Bill & Print", type="primary"):
            if st.session_state.cart:
                for item in st.session_state.cart:
                    for m in st.session_state.medicines:
                        if m["name"] == item["Drug Name"]:
                            m["stock"] -= item["Qty"]
                
                st.session_state.sales.append({
                    "Bill No": bill_no_input,
                    "Date": bill_date,
                    "Customer": cust_name or "Walk-in",
                    "Payment": pay_mode,
                    "Total": cart_total
                })
                
                st.session_state.bill_no = int(bill_no_input) + 1
                st.session_state.cart = []
                st.balloons()
                st.rerun()

elif st.session_state.active_tab == "Wanted List":
    st.markdown("**Wanted List**")
    if "wanted_list_items" not in st.session_state:
        st.session_state.wanted_list_items = []
    
    w_drug = st.text_input("Add Drug to Wanted List:")
    if st.button("Add to Wanted"):
        if w_drug:
            st.session_state.wanted_list_items.append({"Drug": w_drug, "Date": datetime.now().strftime("%Y-%m-%d")})
            st.rerun()
            
    if st.session_state.wanted_list_items:
        st.dataframe(pd.DataFrame(st.session_state.wanted_list_items), use_container_width=True)

else:
    st.write("Module selected:", st.session_state.active_tab)
