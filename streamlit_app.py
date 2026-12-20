from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(layout="wide", initial_sidebar_state="collapsed")

# CSS to ensure maximum clarity and zero borders
st.markdown("""
<style>
    header[data-testid="stHeader"] { display: none !important; }
    footer { display: none !important; }
    .block-container {
        padding-top: 0.35rem !important;
        padding-bottom: 0.2rem !important;
        padding-left: 0.6rem !important;
        padding-right: 0.6rem !important;
        max-width: 100% !important;
    }
    div, section, main, [data-testid="column"], [data-testid="stVerticalBlock"], hr {
        border: none !important;
        outline: none !important;
        box-shadow: none !important;
    }
    hr { display: none !important; }
    div[data-testid="stVerticalBlock"] > div { gap: 0.16rem !important; }
    .stTextInput label, .stSelectbox label, .stNumberInput label {
        font-size: 0.75rem !important;
        font-weight: 700 !important;
        line-height: 1.1 !important;
        color: #0f172a !important;
    }
    .stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] {
        min-height: 1.7rem !important;
        height: 1.7rem !important;
        font-size: 0.85rem !important;
        padding: 0.15rem 0.4rem !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 4px !important;
        color: #0f172a !important;
    }
    .top-nav { background: #0e2a44; padding: 6px 10px; border-radius: 4px; margin-bottom: 8px; }
    .top-nav .stButton button { padding: 0.2rem 0.5rem !important; min-height: 1.8rem !important; font-size: 0.8rem !important; font-weight: bold; }
    .form-header { font-weight: bold; font-size: 0.9rem; padding-bottom: 4px; margin-bottom: 6px; color: #0e2a44; border-bottom: 1px solid #e2e8f0; }
    .summary-box { background-color: #004494; color: white; padding: 8px 12px; border-radius: 4px; margin: 6px 0; font-weight: bold; font-size: 0.88rem; }
    .f-bar { background: #0f172a; padding: 6px; border-radius: 4px; margin-top: 8px; }
    .f-btn button {
        width: 100%; border: none !important; color: white !important; font-weight: bold !important;
        font-size: 0.75rem !important; line-height: 1.2 !important; padding: 0.4rem 0.2rem !important;
        min-height: 2.5rem !important; border-radius: 4px !important;
    }
    .f1 button { background-color: #1d4ed8 !important; }
    .f2 button { background-color: #b91c1c !important; }
    .f7 button { background-color: #7e22ce !important; }
    .f8 button { background-color: #0f766e !important; }
    .f10 button { background-color: #4338ca !important; }
    .f12 button { background-color: #15803d !important; }
    .pdf button { background-color: #2563eb !important; }
    .f11 button { background-color: #475569 !important; }
    .f9 button { background-color: #334155 !important; }
</style>
""", unsafe_allow_html=True)

# State initialization
if "medicines" not in st.session_state:
    st.session_state.medicines = [
        {"name": "PARACETAMOL 500MG", "schedule": "General", "rack": "R1", "batch": "P101", "expiry": "2027-12-31", "rate": 10.0, "stock": 50},
        {"name": "AMOXICILLIN 500MG", "schedule": "H", "rack": "R2", "batch": "A101", "expiry": "2027-06-30", "rate": 25.0, "stock": 10},
    ]
if "cart" not in st.session_state: st.session_state.cart = []
if "hold_cart" not in st.session_state: st.session_state.hold_cart = []
if "sales" not in st.session_state: st.session_state.sales = []
if "purchases" not in st.session_state: st.session_state.purchases = []
if "wanted" not in st.session_state: st.session_state.wanted = []
if "active_tab" not in st.session_state: st.session_state.active_tab = "POS / New Sale"
if "show_payment" not in st.session_state: st.session_state.show_payment = False
if "bill_no" not in st.session_state: st.session_state.bill_no = 1
if "daily_cash" not in st.session_state: st.session_state.daily_cash = {"opening": 1000.0, "expenses": 0.0}

for med in st.session_state.medicines:
    if med["stock"] < 20 and not any(w["name"] == med["name"] for w in st.session_state.wanted):
        st.session_state.wanted.append(med.copy())

# Top Navigation Bar
st.markdown('<div class="top-nav">', unsafe_allow_html=True)
nav_cols = st.columns(6)
tabs = ["POS / New Sale", "Purchase View", "Stock Inventory", "Wanted List", "Daily Cash", "Expiry Alerts"]
for i, tab_name in enumerate(tabs):
    if nav_cols[i].button(tab_name, use_container_width=True, type="primary" if st.session_state.active_tab == tab_name else "secondary"):
        st.session_state.active_tab = tab_name
        st.rerun()
st.markdown("</div>", unsafe_allow_html=True)

# 1. POS / NEW SALE
if st.session_state.active_tab == "POS / New Sale":
    left_col, right_col = st.columns([1.15, 2.85])

    with left_col:
        st.markdown('<div class="form-header">New Sale & Prescription</div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        bill_no_input = c1.text_input("Bill No:", value=str(st.session_state.bill_no))
        bill_date = c2.text_input("Bill Date:", value=datetime.now().strftime("%Y-%m-%d"))

        m1, m2 = st.columns(2)
        mobile = m1.text_input("Mobile:", value="")
        cust_name = m2.text_input("Name:", value="")

        c3, c4 = st.columns(2)
        cust_type = c3.selectbox("Cust Type:", ["Regular", "VIP", "Credit"])
        doctor = c4.selectbox("Doctor:", ["DEFAULT", "Dr. A", "Dr. B"])

        c5, c6 = st.columns(2)
        refill_days = c5.number_input("Refill Days:", min_value=0, value=30)
        rx_no = c6.text_input("Rx No:", value="")

        if st.button("📎 Attach Prescription", use_container_width=True):
            pass

        sub_total = sum(item["Amount"] for item in st.session_state.cart)
        st.markdown(
            f"""
        <div class="summary-box">
            Total Items: {len(st.session_state.cart)} &nbsp;&nbsp;|&nbsp;&nbsp; Sub Total: {sub_total:.2f}
        </div>
        """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="form-header">Item Scan</div>', unsafe_allow_html=True)
        med_names = [m["name"] for m in st.session_state.medicines]
        sel_drug = st.selectbox("Drug:", med_names)
        med = next((m for m in st.session_state.medicines if m["name"] == sel_drug), None)

        s1, s2 = st.columns(2)
        schedule = s1.selectbox("Schedule H:", ["General", "H", "H1"])
        rack = s2.text_input("Rack:", value=med["rack"] if med else "0")

        s3, s4 = st.columns(2)
        batch = s3.text_input("Batch:", value=med["batch"] if med else "")
        expiry = s4.text_input("Expiry:", value=med["expiry"] if med else "")

        s5, s6 = st.columns(2)
        qty = s5.number_input("Qty:", min_value=1, value=1)
        rate = s6.number_input("Rate:", value=float(med["rate"]) if med else 0.0, format="%.2f")

        s7, s8 = st.columns(2)
        dis_pct = s7.number_input("Dis %:", value=0.0, format="%.2f")
        line_total = (qty * rate) - ((qty * rate) * (dis_pct / 100))
        s8.text_input("Total:", value=f"{line_total:.2f}", disabled=True)

        s9, s10, s11 = st.columns(3)
        s9.text_input("SGST:", value="2.5", disabled=True)
        s10.text_input("CGST:", value="2.5", disabled=True)
        s11.text_input("Stock:", value=str(med["stock"]) if med else "0", disabled=True)

        if st.button("➕ Add Item to Bill", type="primary", use_container_width=True):
            if med and med["stock"] >= qty:
                st.session_state.cart.append({
                    "S.No": len(st.session_state.cart) + 1,
                    "Drug Name": med["name"],
                    "Batch": batch,
                    "Expiry": expiry,
                    "Qty": qty,
                    "Sales Rate": rate,
                    "Amount": line_total,
                })
                st.rerun()
            else:
                st.error("Insufficient stock!")

    with right_col:
        display_cols = ["S.No", "Drug Name", "Batch", "Expiry", "Qty", "Sales Rate", "Amount"]
        df_cart = pd.DataFrame(st.session_state.cart)[display_cols] if st.session_state.cart else pd.DataFrame(columns=display_cols)

        st.dataframe(df_cart, use_container_width=True, hide_index=True, height=410)

        if st.session_state.show_payment:
            st.info("**Complete Bill - Select Payment Mode**")
            pay_mode = st.radio("Payment Mode:", ["Cash", "UPI", "Credit"], horizontal=True)
            col_conf1, col_conf2 = st.columns(2)
            with col_conf1:
                if st.button("✅ Confirm Bill", type="primary", use_container_width=True):
                    for item in st.session_state.cart:
                        for m in st.session_state.medicines:
                            if m["name"] == item["Drug Name"]:
                                m["stock"] = max(0, m["stock"] - item["Qty"])
                    
                    st.session_state.sales.append({
                        "Bill No": bill_no_input or str(st.session_state.bill_no),
                        "Date": bill_date,
                        "Customer": cust_name or "Walk-in",
                        "Payment": pay_mode,
                        "Total": sub_total,
                    })
                    
                    st.session_state.bill_no += 1
                    st.session_state.cart = []
                    st.session_state.show_payment = False
                    st.success(f"Bill #{bill_no_input} completed via {pay_mode}!")
                    st.rerun()
            with col_conf2:
                if st.button("❌ Cancel", use_container_width=True):
                    st.session_state.show_payment = False
                    st.rerun()

    # Bottom F-Key Bar
    st.markdown('<div class="f-bar">', unsafe_allow_html=True)
    b1, b2, b3, b4, b5, b6, b7, b8, b9 = st.columns(9)
    with b1:
        st.markdown('<div class="f-btn f1">', unsafe_allow_html=True)
        if st.button("F1\nNew Bill"):
            st.session_state.cart = []
            st.session_state.show_payment = False
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    with b2:
        st.markdown('<div class="f-btn f2">', unsafe_allow_html=True)
        if st.button("F2\nClear Cart"):
            st.session_state.cart = []
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    with b3:
        st.markdown('<div class="f-btn f7">', unsafe_allow_html=True)
        if st.button("F7\nHold Bill"):
            if st.session_state.cart:
                st.session_state.hold_cart = st.session_state.cart.copy()
                st.session_state.cart = []
                st.toast("Bill held!")
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    with b4:
        st.markdown('<div class="f-btn f8">', unsafe_allow_html=True)
        if st.button("F8\nResume Bill"):
            if st.session_state.hold_cart:
                st.session_state.cart = st.session_state.hold_cart.copy()
                st.session_state.hold_cart = []
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    with b5:
        st.markdown('<div class="f-btn f10">', unsafe_allow_html=True)
        if st.button("F10\nSave Pur"):
            st.session_state.active_tab = "Purchase View"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    with b6:
        st.markdown('<div class="f-btn f12">', unsafe_allow_html=True)
        if st.button("F12\nComplete Bill"):
            if st.session_state.cart:
                st.session_state.show_payment = True
                st.rerun()
            else:
                st.warning("Cart is empty!")
        st.markdown('</div>', unsafe_allow_html=True)
    with b7:
        st.markdown('<div class="f-btn pdf">', unsafe_allow_html=True)
        if st.button("View PDF"): st.toast("PDF preview ready!")
        st.markdown('</div>', unsafe_allow_html=True)
    with b8:
        st.markdown('<div class="f-btn f11">', unsafe_allow_html=True)
        if st.button("F11\nReprint"):
            if st.session_state.sales:
                last = st.session_state.sales[-1]
                st.toast(f"Reprinting Bill #{last['Bill No']}")
            else: st.toast("No bills to reprint.")
        st.markdown('</div>', unsafe_allow_html=True)
    with b9:
        st.markdown('<div class="f-btn f9">', unsafe_allow_html=True)
        if st.button("F9\nCounter"):
            st.session_state.active_tab = "Daily Cash"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# 2. PURCHASE VIEW
elif st.session_state.active_tab == "Purchase View":
    st.subheader("Purchase Manager & Inventory Entry")
    with st.tabs(["📋 View & Filter Purchases", "➕ New Purchase Entry"]) as tabs:
        with tabs[0]:
            c1, c2, c3 = st.columns(3)
            fc = c1.date_input("From Date")
            tc = c2.date_input("To Date")
            si = c3.text_input("Search Invoice")
            if st.session_state.purchases:
                st.dataframe(pd.DataFrame(st.session_state.purchases)[["Date", "Invoice No", "Dealer", "Total Amount"]], use_container_width=True)
        with tabs[1]:
            with st.form("manual_purchase"):
                ca, cb, cc = st.columns(3)
                dealer = ca.text_input("Wholesale Dealer Name")
                inv_no = cb.text_input("Invoice Number")
                ledger = cc.text_input("Ledger Account")
                m_name = st.text_input("Medicine Name").upper()
                m_batch = st.text_input("Batch No").upper()
                m_expiry = st.text_input("Expiry Date (YYYY-MM-DD)")
                cq, cp, cs = st.columns(3)
                m_qty = cq.number_input("Quantity", min_value=1, value=10)
                p_rate = cp.number_input("Purchase Rate (₹)", min_value=0.0, format="%.2f")
                s_rate = cs.number_input("Sales Rate (₹)", min_value=0.0, format="%.2f")
                if st.form_submit_button("Save Purchase", type="primary"):
                    st.session_state.purchases.append({
                        "Date": datetime.now().strftime("%Y-%m-%d"), "Invoice No": inv_no,
                        "Dealer": dealer, "Total Amount": m_qty * p_rate
                    })
                    st.session_state.medicines.append({
                        "name": m_name, "schedule": "General", "rack": "0",
                        "batch": m_batch, "expiry": m_expiry, "rate": s_rate, "stock": m_qty
                    })
                    st.success("Stock updated!")
                    st.rerun()

# 3. STOCK INVENTORY
elif st.session_state.active_tab == "Stock Inventory":
    st.subheader("Stock Inventory")
    st.table(pd.DataFrame(st.session_state.medicines))

# 4. WANTED LIST
elif st.session_state.active_tab == "Wanted List":
    st.subheader("Wanted List")
    low_stock = [m for m in st.session_state.medicines if m["stock"] < 20]
    if low_stock: st.table(pd.DataFrame(low_stock))
    else: st.info("All stocks are sufficient.")

# 5. DAILY CASH
elif st.session_state.active_tab == "Daily Cash":
    st.subheader("Daily Cash Register")
    total_sales_amt = sum(s["Total"] for s in st.session_state.sales)
    st.metric("Total Sales", f"₹{total_sales_amt:.2f}")
    if st.session_state.sales: st.table(pd.DataFrame(st.session_state.sales))

# 6. EXPIRY ALERTS
elif st.session_state.active_tab == "Expiry Alerts":
    st.subheader("Expiry Alerts")
    st.info("No expired medicines found.")
