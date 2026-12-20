import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import urllib.parse

# Page Config - Wide layout
st.set_page_config(page_title="Medical Shop POS System", layout="wide")

# Exact Zoom & Compact Desktop POS Styling
st.markdown("""
<style>
    header[data-testid="stHeader"] { height: 0rem; visibility: hidden; }
    .block-container {
        padding-top: 0.4rem !important;
        padding-bottom: 0.4rem !important;
        padding-left: 0.8rem !important;
        padding-right: 0.8rem !important;
        max-width: 100% !important;
    }
    html, body, [class*="css"] { font-size: 11px !important; }
    div[data-testid="stVerticalBlock"] > div { gap: 0.25rem !important; }
    .stButton > button {
        width: 100%;
        padding: 0.15rem 0.2rem !important;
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
        border-radius: 3px; font-size: 11px; margin-bottom: 3px;
    }
    .alert-bar {
        background-color: #f8d7da; color: #721c24; padding: 3px 10px;
        border-radius: 3px; font-size: 11px; font-weight: bold;
        text-align: center; margin-bottom: 5px;
    }
    .summary-bar {
        background-color: #0b2d5b; color: white; padding: 6px 10px;
        border-radius: 3px; margin: 5px 0; font-size: 12px;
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
        {"name": "Azithromycin 500mg", "schedule": "H1", "rack": "R3", "batch": "Z309", "expiry": "05/2027", "rate": 120.00, "stock": 12},
    ]

if "cart" not in st.session_state:
    st.session_state.cart = []
if "wanted_cart" not in st.session_state:
    st.session_state.wanted_cart = []
if "bill_no" not in st.session_state:
    st.session_state.bill_no = 550
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "POS / New Sale"
if "sales" not in st.session_state:
    st.session_state.sales = []
if "returns" not in st.session_state:
    st.session_state.returns = []
if "purchases" not in st.session_state:
    st.session_state.purchases = []
if "h1" not in st.session_state:
    st.session_state.h1 = []
if "customers" not in st.session_state:
    st.session_state.customers = []

# ---------------- TOP STATUS & ALERT BARS ----------------
total_sales = sum(s["Total"] for s in st.session_state.sales)
cash_sales = sum(s["Total"] for s in st.session_state.sales if s["Payment"] == "Cash")
upi_sales = sum(s["Total"] for s in st.session_state.sales if s["Payment"] == "UPI")
credit_sales = sum(s["Total"] for s in st.session_state.sales if s["Payment"] == "Credit")
low_stock_cnt = sum(1 for m in st.session_state.medicines if m["stock"] < 20)

st.markdown(f"""
<div class="top-bar">
    <b>Today Purchase:</b> ₹0.00 &nbsp;|&nbsp;
    <b>Today Sales:</b> ₹{total_sales:.2f} &nbsp;|&nbsp;
    <b>Cash Sales:</b> ₹{cash_sales:.2f} &nbsp;|&nbsp;
    <b>Credit Sales:</b> ₹{credit_sales:.2f} &nbsp;|&nbsp;
    <b>UPI Amount:</b> ₹{upi_sales:.2f} &nbsp;|&nbsp;
    <b>Mobile Server:</b> ACTIVE
</div>
<div class="alert-bar">
    LIVE ALERTS &gt; Low Stock Items: {low_stock_cnt} &nbsp;|&nbsp;
    Expired Items: 0 &nbsp;|&nbsp;
    Near Expiry (90 Days): 0 &nbsp;|&nbsp;
    License Valid Till: Lifetime
</div>
""", unsafe_allow_html=True)

# ---------------- TOP 2-ROW NAVIGATION ----------------
row1 = ["POS / New Sale", "Returns", "Purchase", "Products Master", "Stock Inventory", "Wanted List", "Reports & A/c", "H1 Register"]
row2 = ["Daily Register", "Daily Cash", "Cust History", "AI Support", "Settings", "Expiry Alerts", "WhatsApp", "Counter/Sale"]

cols1 = st.columns(len(row1))
for i, tab in enumerate(row1):
    if cols1[i].button(tab, key=f"r1_{tab}", type="primary" if st.session_state.active_tab == tab else "secondary"):
        st.session_state.active_tab = tab
        st.rerun()

cols2 = st.columns(len(row2))
for i, tab in enumerate(row2):
    if cols2[i].button(tab, key=f"r2_{tab}", type="primary" if st.session_state.active_tab == tab else "secondary"):
        st.session_state.active_tab = tab
        st.rerun()

# ---------------- 1. POS / NEW SALE ----------------
if st.session_state.active_tab == "POS / New Sale":
    left_col, right_col = st.columns([1.15, 2.85])

    with left_col:
        st.markdown("**New Sale & Prescription**")
        c1, c2 = st.columns(2)
        c1.text_input("Bill No:", value=str(st.session_state.bill_no), disabled=True)
        bill_date = c2.text_input("Bill Date:", value=datetime.now().strftime("%d/%b/%Y"))

        c3, c4 = st.columns(2)
        mobile = c3.text_input("Mobile:")
        cust_name = c4.text_input("Name:")

        c5, c6 = st.columns(2)
        c5.selectbox("Cust Type:", ["Regular", "VIP", "Credit"])
        doctor = c6.selectbox("Doctor:", ["DEFAULT", "Dr. Kumar", "Dr. Priya"])

        c7, c8 = st.columns(2)
        refill_days = c7.number_input("Refill Days:", min_value=0, value=30)
        rx_no = c8.text_input("Rx No:", value="RX-001")

        st.file_uploader("Attach Prescription", type=["jpg", "png", "pdf"], label_visibility="collapsed")

        # Live calculation for Item Scan
        st.markdown("**Item Scan**")
        med_names = [m["name"] for m in st.session_state.medicines]
        sel_drug = st.selectbox("Drug:", med_names)
        med = next(m for m in st.session_state.medicines if m["name"] == sel_drug)

        s1, s2 = st.columns(2)
        schedule = s1.selectbox("Schedule H:", ["General", "H", "H1"], index=["General", "H", "H1"].index(med["schedule"]))
        s2.text_input("Rack:", value=med.get("rack", "0"))

        s3, s4 = st.columns(2)
        batch = s3.text_input("Batch:", value=med["batch"])
        expiry = s4.text_input("Expiry:", value=med["expiry"])

        s5, s6 = st.columns(2)
        qty = s5.number_input("Qty:", min_value=1, max_value=max(1, med["stock"]), value=1)
        rate = s6.number_input("Rate:", value=float(med["rate"]), format="%.2f")

        s7, s8 = st.columns(2)
        dis_pct = s7.number_input("Dis %:", value=0.0, format="%.2f")
        base_amt = qty * rate
        discount_amt = base_amt * (dis_pct / 100)
        base_after_dis = base_amt - discount_amt

        sgst_col, cgst_col = st.columns(2)
        sgst = sgst_col.number_input("SGST:", value=2.5, format="%.2f")
        cgst = cgst_col.number_input("CGST:", value=2.5, format="%.2f")
        tax_amt = base_after_dis * ((sgst + cgst) / 100)
        line_total = base_after_dis + tax_amt

        s11, s12 = st.columns(2)
        s11.text_input("Total:", value=f"{line_total:.2f}", disabled=True)
        s12.text_input("Stock:", value=str(med["stock"]), disabled=True)

        b1, b2 = st.columns(2)
        if b1.button("Add Item", type="primary"):
            st.session_state.cart.append({
                "S.No": len(st.session_state.cart) + 1,
                "Drug Name": med["name"], "Batch": batch, "Expiry": expiry,
                "Qty": qty, "Sales Rate": rate, "Amount": round(line_total, 2),
                "Schedule": schedule
            })
            st.rerun()
        if b2.button("Clear Item"):
            st.session_state.cart = []
            st.rerun()

    with right_col:
        display_cols = ["S.No", "Drug Name", "Batch", "Expiry", "Qty", "Sales Rate", "Amount"]
        df_cart = pd.DataFrame(st.session_state.cart)[display_cols] if st.session_state.cart else pd.DataFrame(columns=display_cols)
        st.dataframe(df_cart, use_container_width=True, hide_index=True, height=340)

        sub_total = sum(item["Amount"] for item in st.session_state.cart)
        st.markdown(f"""
        <div class="summary-bar">
            <div style="display:flex; justify-content:space-between;"><span><b>Total Items:</b></span><span><b>{len(st.session_state.cart)}</b></span></div>
            <div style="display:flex; justify-content:space-between;"><span><b>Sub Total:</b></span><span><b>₹{sub_total:.2f}</b></span></div>
        </div>
        """, unsafe_allow_html=True)

        pay_mode = st.radio("Payment Mode:", ["Cash", "UPI", "Credit"], horizontal=True)

        fk = st.columns(9)
        if fk[0].button("F1 New Bill"):
            st.session_state.cart = []
            st.rerun()
        if fk[1].button("F2 Clear Cart"):
            st.session_state.cart = []
            st.rerun()
        fk[2].button("F7 Hold Bill")
        fk[3].button("F8 Resume Bill")
        fk[4].button("F10 Save Pur")
        if fk[5].button("F12 Complete Bill", type="primary"):
            if st.session_state.cart:
                for item in st.session_state.cart:
                    for m in st.session_state.medicines:
                        if m["name"] == item["Drug Name"]:
                            m["stock"] = max(0, m["stock"] - item["Qty"])
                    if item["Schedule"] in ["H", "H1"]:
                        st.session_state.h1.append({"Date": bill_date, "Bill No": st.session_state.bill_no, "Patient": cust_name or "Walk-in", "Doctor": doctor, "Drug": item["Drug Name"], "Qty": item["Qty"], "Rx": rx_no})
                st.session_state.sales.append({"Bill No": st.session_state.bill_no, "Date": bill_date, "Customer": cust_name or "Walk-in", "Mobile": mobile, "Payment": pay_mode, "Total": round(sub_total, 2)})
                if mobile:
                    next_refill = (datetime.now() + timedelta(days=int(refill_days))).strftime("%d/%m/%Y")
                    st.session_state.customers.append({"Name": cust_name or "Customer", "Mobile": mobile, "Last Bill": st.session_state.bill_no, "Next Refill": next_refill})
                st.session_state.bill_no += 1
                st.session_state.cart = []
                st.rerun()
        fk[6].button("View PDF")
        fk[7].button("F11 Reprint")
        fk[8].button("F9 Counter")

# ---------------- 2. WANTED LIST (SPLIT-SCREEN) ----------------
elif st.session_state.active_tab == "Wanted List":
    st.markdown("**Split-Screen Wanted List (Select Low Stock on Left → Add to Cart on Right)**")

    top_c1, top_c2, top_c3, top_c4, top_c5, top_c6 = st.columns([1.2, 2, 1.5, 0.8, 0.8, 1])
    w_date = top_c1.text_input("Order Date:", value=datetime.now().strftime("%d-%b-%Y"))
    w_drug = top_c2.text_input("Drug Name:")
    w_supplier = top_c3.text_input("Supplier Name:", value="ALL")
    top_c4.number_input("P.Rate:", value=0.0, format="%.2f")
    w_qty = top_c5.number_input("Required Qty:", min_value=1, value=20)
    top_c6.write("")
    if top_c6.button("+ Add to Cart", type="primary"):
        if w_drug.strip():
            st.session_state.wanted_cart.append({
                "S.No": len(st.session_state.wanted_cart) + 1,
                "Date": w_date,
                "Drug Name": w_drug.strip(),
                "Supplier Name": w_supplier.strip() or "ALL",
                "Stock": 0,
                "Req Qty": int(w_qty)
            })
            st.rerun()

    left_w, right_w = st.columns([1.2, 2.8])

    with left_w:
        st.markdown("**Low Stock Suggestions (Stock < 20)**")
        low_items = [m for m in st.session_state.medicines if m["stock"] < 20]
        if low_items:
            df_low = pd.DataFrame([{"Drug Name": m["name"], "Stock": m["stock"], "Min": 20} for m in low_items])
            st.dataframe(df_low, use_container_width=True, hide_index=True, height=280)
            if st.button("Add All Low Stock →"):
                existing_names = {c["Drug Name"].lower() for c in st.session_state.wanted_cart}
                for m in low_items:
                    if m["name"].lower() not in existing_names:
                        st.session_state.wanted_cart.append({
                            "S.No": len(st.session_state.wanted_cart) + 1,
                            "Date": w_date,
                            "Drug Name": m["name"],
                            "Supplier Name": "ALL",
                            "Stock": m["stock"],
                            "Req Qty": 20
                        })
                st.rerun()
        else:
            st.success("All stock OK!")

    with right_w:
        st.markdown("**Wanted Items Cart (Ready to Order)**")
        cart_cols = ["S.No", "Date", "Drug Name", "Supplier Name", "Stock", "Req Qty"]
        if st.session_state.wanted_cart:
            df_wcart = pd.DataFrame(st.session_state.wanted_cart)[cart_cols]
        else:
            df_wcart = pd.DataFrame(columns=cart_cols)
        st.dataframe(df_wcart, use_container_width=True, hide_index=True, height=280)

    b1, b2, b3, b4 = st.columns([1, 1, 1, 1.5])
    if b1.button("Remove Selected"):
        if st.session_state.wanted_cart:
            st.session_state.wanted_cart.pop()
            st.rerun()
    if b2.button("Clear Entire Cart"):
        st.session_state.wanted_cart = []
        st.rerun()
    if b3.button("Save Order"):
        st.success(f"{len(st.session_state.wanted_cart)} items saved!")
    if st.session_state.wanted_cart:
        order_lines = "\n".join([f"{i+1}. {x['Drug Name']} - Qty: {x['Req Qty']} ({x['Supplier Name']})" for i, x in enumerate(st.session_state.wanted_cart)])
        wa_text = urllib.parse.quote(f"Wanted Order ({w_date}):\n{order_lines}")
        b4.markdown(f"[📲 Print & Select WhatsApp](https://wa.me/?text={wa_text})")

    fk = st.columns(9)
    if fk[0].button("F1 New Bill"):
        st.session_state.active_tab = "POS / New Sale"
        st.rerun()
    fk[1].button("F2 Clear Cart")
    fk[2].button("F7 Hold Bill")
    fk[3].button("F8 Resume Bill")
    fk[4].button("F10 Save Pur")
    fk[5].button("F12 Complete Bill", type="primary")
    fk[6].button("View PDF")
    fk[7].button("F11 Reprint")
    fk[8].button("F9 Counter")

# ---------------- OTHER MODULES ----------------
elif st.session_state.active_tab == "Returns":
    st.subheader("Returns")
    with st.form("ret"):
        r_bill = st.text_input("Bill No")
        r_drug = st.selectbox("Drug", [m["name"] for m in st.session_state.medicines])
        r_qty = st.number_input("Qty", min_value=1, value=1)
        if st.form_submit_button("Process Return"):
            med = next(m for m in st.session_state.medicines if m["name"] == r_drug)
            med["stock"] += r_qty
            st.session_state.returns.append({"Bill": r_bill, "Drug": r_drug, "Qty": r_qty})
            st.success("Return saved!")
    if st.session_state.returns:
        st.dataframe(pd.DataFrame(st.session_state.returns), use_container_width=True, hide_index=True)

elif st.session_state.active_tab == "Purchase":
    st.subheader("Purchase Entry")
    with st.form("pur"):
        p_dist = st.text_input("Distributor")
        p_drug = st.text_input("Drug Name")
        p_batch = st.text_input("Batch")
        p_exp = st.text_input("Expiry (MM/YYYY)", value="12/2027")
        p_qty = st.number_input("Qty", min_value=1, value=10)
        p_rate = st.number_input("Sales Rate", value=10.0)
        if st.form_submit_button("Save Purchase"):
            st.session_state.purchases.append({"Dist": p_dist, "Drug": p_drug, "Qty": p_qty})
            st.session_state.medicines.append({"name": p_drug, "schedule": "General", "rack": "R1", "batch": p_batch, "expiry": p_exp, "rate": p_rate, "stock": p_qty})
            st.success("Purchase saved!")
    if st.session_state.purchases:
        st.dataframe(pd.DataFrame(st.session_state.purchases), use_container_width=True, hide_index=True)

elif st.session_state.active_tab in ["Products Master", "Stock Inventory"]:
    st.subheader(st.session_state.active_tab)
    st.dataframe(pd.DataFrame(st.session_state.medicines), use_container_width=True, hide_index=True)

elif st.session_state.active_tab in ["Reports & A/c", "Daily Register", "Daily Cash", "Counter/Sale"]:
    st.subheader(st.session_state.active_tab)
    st.dataframe(pd.DataFrame(st.session_state.sales), use_container_width=True, hide_index=True)

elif st.session_state.active_tab == "H1 Register":
    st.subheader("H1 Register")
    st.dataframe(pd.DataFrame(st.session_state.h1), use_container_width=True, hide_index=True)

elif st.session_state.active_tab == "Cust History":
    st.subheader("Customer History")
    st.dataframe(pd.DataFrame(st.session_state.customers), use_container_width=True, hide_index=True)

elif st.session_state.active_tab == "AI Support":
    st.subheader("AI Support")
    q = st.text_input("Ask about stock, expiry, or sales:")
    if q:
        st.info(f"Bills: {len(st.session_state.sales)} | Medicines: {len(st.session_state.medicines)}")

elif st.session_state.active_tab == "Settings":
    st.subheader("Settings")
    st.session_state.shop["name"] = st.text_input("Shop Name", value=st.session_state.shop["name"])
    st.session_state.shop["phone"] = st.text_input("Phone", value=st.session_state.shop["phone"])

elif st.session_state.active_tab == "Expiry Alerts":
    st.subheader("Expiry Alerts")
    st.dataframe(pd.DataFrame(st.session_state.medicines)[["name", "batch", "expiry", "stock"]], use_container_width=True, hide_index=True)

elif st.session_state.active_tab == "WhatsApp":
    st.subheader("Monthly Customer WhatsApp")
    for c in st.session_state.customers:
        msg = f"வணக்கம் {c['Name']}, உங்கள் மாதாந்திர மருந்துகள் மீண்டும் தேவைப்படும் நேரம் வந்துவிட்டது. - {st.session_state.shop['name']}"
        url = f"https://wa.me/91{c['Mobile']}?text={urllib.parse.quote(msg)}"
        st.markdown(f"- **{c['Name']}** ({c['Mobile']}) | Refill: {c['Next Refill']} → [Send WhatsApp]({url})")
