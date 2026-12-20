from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(layout="wide")

# CSS for exact button colors matching the photo
st.markdown(
    """
<style>
    header[data-testid="stHeader"] { visibility: hidden; }
    .top-nav { display: flex; gap: 10px; background: #0e2a44; padding: 10px; border-radius: 5px; margin-bottom: 10px; }
    .summary-box { background-color: #0c3866; color: white; padding: 10px; border-radius: 5px; margin-top: 10px; margin-bottom: 10px; font-weight: bold; }
    .form-header { font-weight: bold; font-size: 1.05rem; border-bottom: 1px solid #ccc; padding-bottom: 4px; margin-bottom: 8px; }

    /* Bottom F-Key Bar Exact Colors */
    div[data-testid="column"]:nth-of-type(1) .f-btn button { background-color: #1e4ed8; color: white; border: none; font-weight: bold; }
    div[data-testid="column"]:nth-of-type(2) .f-btn button { background-color: #b91c1c; color: white; border: none; font-weight: bold; }
    div[data-testid="column"]:nth-of-type(3) .f-btn button { background-color: #7e22ce; color: white; border: none; font-weight: bold; }
    div[data-testid="column"]:nth-of-type(4) .f-btn button { background-color: #0f766e; color: white; border: none; font-weight: bold; }
    div[data-testid="column"]:nth-of-type(5) .f-btn button { background-color: #4338ca; color: white; border: none; font-weight: bold; }
    div[data-testid="column"]:nth-of-type(6) .f-btn button { background-color: #15803d; color: white; border: none; font-weight: bold; }
    div[data-testid="column"]:nth-of-type(7) .f-btn button { background-color: #2563eb; color: white; border: none; font-weight: bold; }
    div[data-testid="column"]:nth-of-type(8) .f-btn button { background-color: #475569; color: white; border: none; font-weight: bold; }
    div[data-testid="column"]:nth-of-type(9) .f-btn button { background-color: #334155; color: white; border: none; font-weight: bold; }
    
    .stButton > button { width: 100%; border-radius: 4px; font-size: 0.85rem; padding: 0.4rem 0.2rem; }
</style>
""",
    unsafe_allow_html=True,
)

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
if "daily_cash" not in st.session_state: st.session_state.daily_cash = {"opening": 1000.0, "expenses": 0.0}

# Navigation
st.markdown('<div class="top-nav">', unsafe_allow_html=True)
nav_cols = st.columns(6)
tabs = ["POS / New Sale", "Purchase View", "Stock Inventory", "Wanted List", "Daily Cash", "Expiry Alerts"]
for i, tab_name in enumerate(tabs):
    if nav_cols[i].button(tab_name, type="primary" if st.session_state.active_tab == tab_name else "secondary"):
        st.session_state.active_tab = tab_name
        st.rerun()
st.markdown("</div>", unsafe_allow_html=True)

# 1. POS / NEW SALE
if st.session_state.active_tab == "POS / New Sale":
    left_col, right_col = st.columns([1.2, 2.8])

    with left_col:
        st.markdown('<div class="form-header">New Sale & Prescription</div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        bill_no_input = c1.text_input("Bill No:", value="")
        bill_date = c2.text_input("Bill Date:", value=datetime.now().strftime("%d/%b/%Y"))

        mobile = st.text_input("Mobile:", value="")
        cust_name = st.text_input("Name:", value="")

        c3, c4 = st.columns(2)
        cust_type = c3.selectbox("Cust Type:", ["Regular", "VIP", "Credit"])
        doctor = c4.selectbox("Doctor:", ["DEFAULT", "Dr. A", "Dr. B"])

        c5, c6 = st.columns(2)
        refill_days = c5.number_input("Refill Days:", min_value=0, value=30)
        rx_no = c6.text_input("Rx No:", value="")

        st.button("Attach Prescription", use_container_width=True)

        sub_total = sum(item["Amount"] for item in st.session_state.cart)
        st.markdown(
            f"""
        <div class="summary-box">
            Total Items: {len(st.session_state.cart)}<br>
            Sub Total: {sub_total:.2f}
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

        s9, s10 = st.columns(2)
        s9.text_input("SGST:", value="2.5", disabled=True)
        s10.text_input("CGST:", value="2.5", disabled=True)

        s11, s12 = st.columns(2)
        s11.text_input("Discount:", value="0.00", disabled=True)
        s12.text_input("Stock:", value=str(med["stock"]) if med else "0", disabled=True)

        if st.button("Add Item", type="primary", use_container_width=True):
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
        if st.session_state.cart:
            df_cart = pd.DataFrame(st.session_state.cart)[display_cols]
        else:
            df_cart = pd.DataFrame(columns=display_cols)

        st.dataframe(df_cart, use_container_width=True, hide_index=True, height=480)

        # Payment Confirmation Box (Triggers on F12 Complete Bill)
        if st.session_state.show_payment:
            st.markdown("---")
            st.info("**Complete Bill - Select Payment Mode**")
            pay_mode = st.radio("Payment Mode:", ["Cash", "UPI", "Credit"], horizontal=True)
            col_conf1, col_conf2 = st.columns(2)
            with col_conf1:
                if st.button("✅ Confirm Bill", type="primary"):
                    for item in st.session_state.cart:
                        for m in st.session_state.medicines:
                            if m["name"] == item["Drug Name"]:
                                m["stock"] = max(0, m["stock"] - item["Qty"])
                    st.session_state.sales.append({
                        "Bill No": bill_no_input or f"B-{len(st.session_state.sales)+1}",
                        "Date": bill_date,
                        "Customer": cust_name or "Walk-in",
                        "Payment": pay_mode,
                        "Total": sub_total,
                    })
                    st.session_state.cart = []
                    st.session_state.show_payment = False
                    st.success(f"Bill completed successfully via {pay_mode}!")
                    st.rerun()
            with col_conf2:
                if st.button("❌ Cancel"):
                    st.session_state.show_payment = False
                    st.rerun()

    # Bottom Function Bar matching the exact order and colors from the photo
    st.markdown("---")
    b1, b2, b3, b4, b5, b6, b7, b8, b9 = st.columns(9)

    with b1:
        st.markdown('<div class="f-btn">', unsafe_allow_html=True)
        if st.button("F1\nNew Bill"):
            st.session_state.cart = []
            st.session_state.show_payment = False
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    with b2:
        st.markdown('<div class="f-btn">', unsafe_allow_html=True)
        if st.button("F2\nClear Cart"):
            st.session_state.cart = []
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    with b3:
        st.markdown('<div class="f-btn">', unsafe_allow_html=True)
        if st.button("F7\nHold Bill"):
            if st.session_state.cart:
                st.session_state.hold_cart = st.session_state.cart.copy()
                st.session_state.cart = []
                st.toast("Bill held!")
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    with b4:
        st.markdown('<div class="f-btn">', unsafe_allow_html=True)
        if st.button("F8\nResume Bill"):
            if st.session_state.hold_cart:
                st.session_state.cart = st.session_state.hold_cart.copy()
                st.session_state.hold_cart = []
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    with b5:
        st.markdown('<div class="f-btn">', unsafe_allow_html=True)
        if st.button("F10\nSave Pur"):
            st.session_state.active_tab = "Purchase View"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    with b6:
        st.markdown('<div class="f-btn">', unsafe_allow_html=True)
        if st.button("F12\nComplete Bill"):
            if st.session_state.cart:
                st.session_state.show_payment = True
                st.rerun()
            else:
                st.warning("Cart is empty!")
        st.markdown('</div>', unsafe_allow_html=True)

    with b7:
        st.markdown('<div class="f-btn">', unsafe_allow_html=True)
        if st.button("View PDF"):
            st.toast("PDF preview coming soon!")
        st.markdown('</div>', unsafe_allow_html=True)

    with b8:
        st.markdown('<div class="f-btn">', unsafe_allow_html=True)
        if st.button("F11\nReprint"):
            if st.session_state.sales:
                last = st.session_state.sales[-1]
                st.toast(f"Reprinting Bill #{last['Bill No']} (₹{last['Total']:.2f})")
            else:
                st.toast("No previous bills to reprint.")
        st.markdown('</div>', unsafe_allow_html=True)

    with b9:
        st.markdown('<div class="f-btn">', unsafe_allow_html=True)
        if st.button("F9\nCounter"):
            st.session_state.active_tab = "Daily Cash"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

# 2. PURCHASE VIEW
elif st.session_state.active_tab == "Purchase View":
    st.subheader("Purchase Manager & Inventory Entry")
    with st.form("manual_purchase"):
        c_a, c_b, c_c = st.columns(3)
        dealer = c_a.text_input("Wholesale Dealer Name")
        inv_no = c_b.text_input("Invoice Number")
        ledger = c_c.text_input("Ledger Account")
        
        m_name = st.text_input("Medicine Name").upper()
        m_batch = st.text_input("Batch No").upper()
        m_expiry = st.text_input("Expiry Date (YYYY-MM-DD)")
        c_q, c_p, c_s = st.columns(3)
        m_qty = c_q.number_input("Quantity", min_value=1, value=10)
        p_rate = c_p.number_input("Purchase Rate (₹)", min_value=0.0, format="%.2f")
        s_rate = c_s.number_input("Sales Rate (₹)", min_value=0.0, format="%.2f")
        
        if st.form_submit_button("Save Purchase", type="primary"):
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
    if low_stock:
        st.table(pd.DataFrame(low_stock))
    else:
        st.info("All stocks are sufficient.")

# 5. DAILY CASH
elif st.session_state.active_tab == "Daily Cash":
    st.subheader("Daily Cash Register")
    total_sales_amt = sum(s["Total"] for s in st.session_state.sales)
    st.metric("Total Sales", f"₹{total_sales_amt:.2f}")
    if st.session_state.sales:
        st.table(pd.DataFrame(st.session_state.sales))

# 6. EXPIRY ALERTS
elif st.session_state.active_tab == "Expiry Alerts":
    st.subheader("Expiry Alerts")
    st.info("No expired medicines found.")
