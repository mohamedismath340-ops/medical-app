import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import urllib.parse

# Page Config - Wide Desktop Layout
st.set_page_config(page_title="Medical Shop POS System", layout="wide")

# Compact Desktop POS Styling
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
    .summary-bar {
        background-color: #0b2d5b; color: white; padding: 6px 10px;
        border-radius: 3px; margin: 4px 0; font-size: 12px;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- SESSION STATE -----------------
if "shop" not in st.session_state:
    st.session_state.shop = {"name": "My Medical Shop", "phone": "9876543210", "gst": "33XXXXX0000X1Z5"}

if "medicines" not in st.session_state:
    st.session_state.medicines = [
        {"Batch ID": "1", "name": "ACILOC 150 TAB", "schedule": "General", "rack": "R1", "batch": "AB101", "expiry": "2027-12-31", "rate": 45.00, "p_rate": 32.00, "mrp": 48.00, "stock": 90, "supplier": "Meenakshi Pharma"},
        {"Batch ID": "2", "name": "PARACETAMOL 500MG", "schedule": "General", "rack": "R1", "batch": "P204", "expiry": "2027-08-30", "rate": 10.50, "p_rate": 7.00, "mrp": 12.00, "stock": 50, "supplier": "Meenakshi Pharma"},
        {"Batch ID": "3", "name": "AZITHROMYCIN 500MG", "schedule": "H1", "rack": "R3", "batch": "Z309", "expiry": "2027-05-31", "rate": 120.00, "p_rate": 90.00, "mrp": 130.00, "stock": 12, "supplier": "Apollo Pharma"},
    ]

if "cart" not in st.session_state: st.session_state.cart = []
if "hold_cart" not in st.session_state: st.session_state.hold_cart = []
if "wanted_cart" not in st.session_state: st.session_state.wanted_cart = []
if "bill_no" not in st.session_state: st.session_state.bill_no = 550
if "active_tab" not in st.session_state: st.session_state.active_tab = "POS / New Sale"
if "sales" not in st.session_state: st.session_state.sales = []
if "returns" not in st.session_state: st.session_state.returns = []
if "purchases" not in st.session_state: st.session_state.purchases = []
if "h1" not in st.session_state: st.session_state.h1 = []
if "customers" not in st.session_state: st.session_state.customers = []
if "daily_cash" not in st.session_state: st.session_state.daily_cash = []

# ---------------- TOP STATUS & LIVE ALERT BARS ----------------
total_sales = sum(s["Total"] for s in st.session_state.sales)
cash_sales = sum(s["Total"] for s in st.session_state.sales if s["Payment"] == "Cash")
upi_sales = sum(s["Total"] for s in st.session_state.sales if s["Payment"] == "UPI")
credit_sales = sum(s["Total"] for s in st.session_state.sales if s["Payment"] == "Credit")
total_purchase = sum(p.get("Total", 0) for p in st.session_state.purchases)
low_stock_cnt = sum(1 for m in st.session_state.medicines if m["stock"] < 20)

st.markdown(f"""
<div class="top-bar">
    <b>Today Purchase:</b> ₹{total_purchase:.2f} &nbsp;|&nbsp;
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
row2 = ["Daily Register", "Daily Cash", "Cust History", "AI Support", "Settings", "Expiry Alerts", "WhatsApp"]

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

# ---------------- HELPER: BOTTOM F-KEY BAR ----------------
def render_fkey_bar(prefix=""):
    fk = st.columns(9)
    if fk[0].button("F1 New Bill", key=f"{prefix}f1"):
        st.session_state.cart = []
        st.session_state.active_tab = "POS / New Sale"
        st.rerun()
    if fk[1].button("F2 Clear Cart", key=f"{prefix}f2"):
        st.session_state.cart = []
        st.rerun()
    if fk[2].button("F7 Hold Bill", key=f"{prefix}f7"):
        if st.session_state.cart:
            st.session_state.hold_cart = list(st.session_state.cart)
            st.session_state.cart = []
            st.toast("Bill Held!")
            st.rerun()
    if fk[3].button("F8 Resume Bill", key=f"{prefix}f8"):
        if st.session_state.hold_cart:
            st.session_state.cart = list(st.session_state.hold_cart)
            st.session_state.hold_cart = []
            st.toast("Bill Resumed!")
            st.rerun()
    if fk[4].button("F10 Save Pur", key=f"{prefix}f10"):
        st.session_state.active_tab = "Purchase"
        st.rerun()
    complete_clicked = fk[5].button("F12 Complete Bill", type="primary", key=f"{prefix}f12")
    fk[6].button("View PDF", key=f"{prefix}pdf")
    fk[7].button("F11 Reprint", key=f"{prefix}f11")
    if fk[8].button("F9 Counter", key=f"{prefix}f9"):
        st.session_state.active_tab = "Daily Cash"
        st.rerun()
    return complete_clicked

# ---------------- 1. POS / NEW SALE ----------------
if st.session_state.active_tab == "POS / New Sale":
    left_col, right_col = st.columns([1.15, 2.85])

    with left_col:
        st.markdown("**New Sale & Prescription**")
        c1, c2 = st.columns(2)
        bill_no_input = c1.text_input("Bill No:", value=str(st.session_state.bill_no))
        bill_date = c2.text_input("Bill Date:", value=datetime.now().strftime("%Y-%m-%d"))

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

        sub_total = sum(item["Amount"] for item in st.session_state.cart)
        st.markdown(f"""
        <div class="summary-bar">
            <div style="display:flex; justify-content:space-between;"><span><b>Total Items:</b></span><span><b>{len(st.session_state.cart)}</b></span></div>
            <div style="display:flex; justify-content:space-between;"><span><b>Sub Total:</b></span><span><b>₹{sub_total:.2f}</b></span></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("**Item Scan**")
        med_names = [m["name"] for m in st.session_state.medicines]
        sel_drug = st.selectbox("Drug:", med_names)
        med = next(m for m in st.session_state.medicines if m["name"] == sel_drug)

        s1, s2 = st.columns(2)
        schedule = s1.selectbox("Schedule H:", ["General", "H", "H1"], index=["General", "H", "H1"].index(med["schedule"]))
        rack = s2.text_input("Rack:", value=med.get("rack", "0"))

        s3, s4 = st.columns(2)
        batch = s3.text_input("Batch:", value=med["batch"])
        expiry = s4.text_input("Expiry:", value=med["expiry"])

        s5, s6 = st.columns(2)
        qty = s5.number_input("Qty:", min_value=1, value=1)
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
            if med["stock"] <= 0:
                st.warning(f"⚠️ ஸ்டாக் இல்லை (Out of Stock): {med['name']}")
            elif qty > med["stock"]:
                st.warning(f"⚠️ குறைந்த ஸ்டாக்! கைவசம் உள்ளது: {med['stock']}")
            else:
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
        st.dataframe(df_cart, use_container_width=True, hide_index=True, height=390)

        pay_mode = st.radio("Payment Mode (Cash / UPI / Credit):", ["Cash", "UPI", "Credit"], horizontal=True)

        if render_fkey_bar("pos_"):
            if st.session_state.cart:
                for item in st.session_state.cart:
                    for m in st.session_state.medicines:
                        if m["name"] == item["Drug Name"]:
                            m["stock"] = max(0, m["stock"] - item["Qty"])
                    if item["Schedule"] in ["H", "H1"]:
                        st.session_state.h1.append({
                            "Date": bill_date, "Bill No": bill_no_input,
                            "Patient": cust_name or "Walk-in", "Doctor": doctor,
                            "Drug": item["Drug Name"], "Qty": item["Qty"], "Rx": rx_no
                        })
                st.session_state.sales.append({
                    "Bill No": bill_no_input, "Date": bill_date,
                    "Customer": cust_name or "Walk-in", "Mobile": mobile,
                    "Payment": pay_mode, "Total": round(sub_total, 2), "Status": "ACTIVE"
                })
                if mobile:
                    next_refill = (datetime.now() + timedelta(days=int(refill_days))).strftime("%Y-%m-%d")
                    st.session_state.customers.append({
                        "Name": cust_name or "Customer", "Mobile": mobile,
                        "Last Bill": bill_no_input, "Next Refill": next_refill
                    })
                try:
                    st.session_state.bill_no = int(bill_no_input) + 1
                except ValueError:
                    st.session_state.bill_no += 1
                st.session_state.cart = []
                st.success(f"Bill {bill_no_input} Completed ({pay_mode})!")
                st.rerun()

# ---------------- 2. RETURNS ----------------
elif st.session_state.active_tab == "Returns":
    st.markdown("### 🔄 Sales Return & Stock Reversal Module")
    r_c1, r_c2 = st.columns([2, 1])
    r_bill = r_c1.text_input("Enter Bill ID to Return:")
    r_drug = r_c1.selectbox("Select Medicine to Return:", [m["name"] for m in st.session_state.medicines])
    r_qty = r_c2.number_input("Return Qty:", min_value=1, value=1)
    if st.button("Process Return & Reversal Stock", type="primary"):
        med = next(m for m in st.session_state.medicines if m["name"] == r_drug)
        med["stock"] += r_qty
        st.session_state.returns.append({"Bill ID": r_bill or "MANUAL", "Medicine Name": r_drug, "Qty": r_qty, "Date": datetime.now().strftime("%Y-%m-%d")})
        st.success(f"Returned {r_qty} of {r_drug} & Stock Updated!")
    st.dataframe(pd.DataFrame(st.session_state.returns) if st.session_state.returns else pd.DataFrame(columns=["Bill ID", "Medicine Name", "Qty", "Date"]), use_container_width=True, hide_index=True, height=280)
    render_fkey_bar("ret_")

# ---------------- 3. PURCHASE ----------------
elif st.session_state.active_tab == "Purchase":
    st.markdown("### 📦 Purchase Entry & Invoice Management")
    pc1, pc2, pc3, pc4, pc5, pc6 = st.columns([2, 1.5, 1, 1, 1, 1])
    p_dist = pc1.text_input("Distributor Name:", value="Meenakshi Pharma")
    p_inv = pc2.text_input("Invoice No:", value="INV-001")
    p_drug = pc3.text_input("Drug Name:")
    p_batch = pc4.text_input("Batch:")
    p_exp = pc5.text_input("Expiry:", value="2028-12-31")
    p_qty = pc6.number_input("Qty:", min_value=1, value=10)
    if st.button("Save Entire Invoice & Update Stock (F10)", type="primary"):
        if p_drug.strip():
            st.session_state.purchases.append({"Invoice No": p_inv, "Distributor": p_dist, "Drug Name": p_drug, "Batch": p_batch, "Qty": p_qty, "Total": 0.0})
            st.session_state.medicines.append({"Batch ID": str(len(st.session_state.medicines)+1), "name": p_drug.upper(), "schedule": "General", "rack": "R1", "batch": p_batch, "expiry": p_exp, "rate": 10.0, "p_rate": 8.0, "mrp": 12.0, "stock": p_qty, "supplier": p_dist})
            st.success("Purchase Invoice Saved & Stock Updated!")
            st.rerun()
    st.dataframe(pd.DataFrame(st.session_state.purchases) if st.session_state.purchases else pd.DataFrame(columns=["Invoice No", "Distributor", "Drug Name", "Batch", "Qty", "Total"]), use_container_width=True, hide_index=True, height=280)
    render_fkey_bar("pur_")

# ---------------- 4. STOCK INVENTORY ----------------
elif st.session_state.active_tab in ["Products Master", "Stock Inventory"]:
    st.markdown("### 📦 Live Stock Inventory & Batch-wise Search")
    search_q = st.text_input("Search Stock (Drug Name / Batch ID):")
    df_med = pd.DataFrame(st.session_state.medicines)
    if search_q:
        df_med = df_med[df_med["name"].str.contains(search_q, case=False) | df_med["batch"].str.contains(search_q, case=False)]
    st.dataframe(df_med, use_container_width=True, hide_index=True, height=340)
    render_fkey_bar("stk_")

# ---------------- 5. WANTED LIST (SPLIT-SCREEN) ----------------
elif st.session_state.active_tab == "Wanted List":
    st.markdown("**Split-Screen Wanted List (Select Low Stock on Left → Add to Cart on Right)**")
    top_c1, top_c2, top_c3, top_c4, top_c5, top_c6 = st.columns([1.2, 2, 1.5, 0.8, 0.8, 1])
    w_date = top_c1.text_input("Order Date:", value=datetime.now().strftime("%Y-%m-%d"))
    w_drug = top_c2.text_input("Drug Name:")
    w_supplier = top_c3.text_input("Supplier Name:", value="ALL")
    top_c4.number_input("P.Rate:", value=0.0, format="%.2f")
    w_qty = top_c5.number_input("Required Qty:", min_value=1, value=20)
    top_c6.write("")
    if top_c6.button("+ Add to Cart", type="primary"):
        if w_drug.strip():
            st.session_state.wanted_cart.append({"S.No": len(st.session_state.wanted_cart) + 1, "Date": w_date, "Drug Name": w_drug.strip(), "Supplier Name": w_supplier.strip() or "ALL", "Stock": 0, "Req Qty": int(w_qty)})
            st.rerun()

    left_w, right_w = st.columns([1.2, 2.8])
    with left_w:
        st.markdown("**Low Stock Suggestions (Stock < 20)**")
        low_items = [m for m in st.session_state.medicines if m["stock"] < 20]
        if low_items:
            st.dataframe(pd.DataFrame([{"Drug Name": m["name"], "Stock": m["stock"], "Min": 20} for m in low_items]), use_container_width=True, hide_index=True, height=280)
            if st.button("Add All Low Stock →"):
                existing_names = {c["Drug Name"].lower() for c in st.session_state.wanted_cart}
                for m in low_items:
                    if m["name"].lower() not in existing_names:
                        st.session_state.wanted_cart.append({"S.No": len(st.session_state.wanted_cart) + 1, "Date": w_date, "Drug Name": m["name"], "Supplier Name": m.get("supplier", "ALL"), "Stock": m["stock"], "Req Qty": 20})
                st.rerun()
        else:
            st.success("All stock OK!")
    with right_w:
        st.markdown("**Wanted Items Cart (Ready to Order)**")
        cart_cols = ["S.No", "Date", "Drug Name", "Supplier Name", "Stock", "Req Qty"]
        st.dataframe(pd.DataFrame(st.session_state.wanted_cart)[cart_cols] if st.session_state.wanted_cart else pd.DataFrame(columns=cart_cols), use_container_width=True, hide_index=True, height=280)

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
    render_fkey_bar("wnt_")

# ---------------- 6. REPORTS & A/C ----------------
elif st.session_state.active_tab in ["Reports & A/c", "Daily Register"]:
    st.markdown("### 📊 Financial, Expiry, Damage & Advanced Supplier Reports")
    st.dataframe(pd.DataFrame(st.session_state.sales) if st.session_state.sales else pd.DataFrame(columns=["Bill No", "Date", "Customer", "Payment", "Total", "Status"]), use_container_width=True, hide_index=True, height=340)
    render_fkey_bar("rep_")

# ---------------- 7. DAILY CASH ----------------
elif st.session_state.active_tab == "Daily Cash":
    st.markdown("### 💰 Advanced Daily Cash Management (தினசரி வரவு-செலவு பதிவு)")
    dc1, dc2 = st.columns(2)
    with dc1:
        st.markdown("**INCOME (பணம் உள்ளே வருவது)**")
        open_cash = st.number_input("Opening Cash Balance (ஆரம்ப இருப்பு):", value=0.0, format="%.2f")
        st.text_input("Today Cash Sales (இன்றைய ரொக்க விற்பனை):", value=f"{cash_sales:.2f}", disabled=True)
        bank_wd = st.number_input("Bank Withdrawal (வங்கியிலிருந்து எடுத்தது):", value=0.0, format="%.2f")
        other_inc = st.number_input("Other Income (இதர வருமானம்):", value=0.0, format="%.2f")
    with dc2:
        st.markdown("**EXPENSE (பணம் வெளியே செல்வது)**")
        dist_pay = st.number_input("Distributor Payment (சரக்குக்கு கொடுத்தது):", value=0.0, format="%.2f")
        cust_ret = st.number_input("Customer Returns (வாடிக்கையாளர் திரும்ப கொடுத்தது):", value=0.0, format="%.2f")
        staff_sal = st.number_input("Staff Salary (சம்பளம்):", value=0.0, format="%.2f")
        other_exp = st.number_input("Other Expenses (மற்ற செலவுகள்):", value=0.0, format="%.2f")

    total_inc = open_cash + cash_sales + bank_wd + other_inc
    total_exp = dist_pay + cust_ret + staff_sal + other_exp
    closing_bal = total_inc - total_exp
    st.success(f"**Closing Balance (இறுதி இருப்பு): ₹{closing_bal:.2f}**")
    if st.button("Save / Update Record", type="primary"):
        st.session_state.daily_cash.append({"Date": datetime.now().strftime("%Y-%m-%d"), "Opening": open_cash, "Cash Sales": cash_sales, "Total Expense": total_exp, "Closing": closing_bal})
        st.success("Daily Cash Record Saved!")
    if st.session_state.daily_cash:
        st.dataframe(pd.DataFrame(st.session_state.daily_cash), use_container_width=True, hide_index=True)
    render_fkey_bar("csh_")

# ---------------- 8. AI SUPPORT ----------------
elif st.session_state.active_tab == "AI Support":
    st.markdown("### 🤖 AI Invoice Scanner & Live Inventory Preview")
    st.file_uploader("Upload Invoice (Image / PDF)", type=["jpg", "png", "pdf"])
    st.info("பில் போட்டோவை அப்லோடு செய்ததும் மருந்து விவரங்கள் கீழே பிரித்துக் காட்டப்படும்.")
    st.dataframe(pd.DataFrame(columns=["Item Name", "Batch", "Expiry", "Qty", "P.Rate", "MRP", "Sales Rate", "Type (H1)"]), use_container_width=True, hide_index=True)
    render_fkey_bar("ai_")

# ---------------- 9. EXPIRY ALERTS ----------------
elif st.session_state.active_tab == "Expiry Alerts":
    st.markdown("### 🚨 Expiry & Near-Expiry Analytics Dashboard")
    df_exp = pd.DataFrame(st.session_state.medicines)[["name", "batch", "expiry", "stock", "supplier"]]
    st.dataframe(df_exp, use_container_width=True, hide_index=True, height=320)
    render_fkey_bar("exp_")

# ---------------- 10. H1 REGISTER ----------------
elif st.session_state.active_tab == "H1 Register":
    st.markdown("### 📋 Schedule H & H1 Drug Register (Date Range & Landscape Print)")
    st.dataframe(pd.DataFrame(st.session_state.h1) if st.session_state.h1 else pd.DataFrame(columns=["Date", "Bill No", "Patient", "Doctor", "Drug", "Qty", "Rx"]), use_container_width=True, hide_index=True, height=340)
    render_fkey_bar("h1_")

# ---------------- 11. CUST HISTORY / SETTINGS / WHATSAPP ----------------
elif st.session_state.active_tab == "Cust History":
    st.markdown("### Customer History")
    st.dataframe(pd.DataFrame(st.session_state.customers), use_container_width=True, hide_index=True)
    render_fkey_bar("cust_")

elif st.session_state.active_tab == "Settings":
    st.markdown("### Settings")
    st.session_state.shop["name"] = st.text_input("Shop Name", value=st.session_state.shop["name"])
    st.session_state.shop["phone"] = st.text_input("Phone", value=st.session_state.shop["phone"])
    render_fkey_bar("set_")

elif st.session_state.active_tab == "WhatsApp":
    st.markdown("### Monthly Customer WhatsApp")
    for c in st.session_state.customers:
        msg = f"வணக்கம் {c['Name']}, உங்கள் மாதாந்திர மருந்துகள் மீண்டும் தேவைப்படும் நேரம் வந்துவிட்டது. - {st.session_state.shop['name']}"
        url = f"https://wa.me/91{c['Mobile']}?text={urllib.parse.quote(msg)}"
        st.markdown(f"- **{c['Name']}** ({c['Mobile']}) | Refill: {c['Next Refill']} → [Send WhatsApp]({url})")
    render_fkey_bar("wa_")
