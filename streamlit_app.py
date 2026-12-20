import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import urllib.parse

# Page Config - Wide layout to match desktop POS
st.set_page_config(page_title="Medical Shop POS System", layout="wide")

# Custom CSS to match the exact blue/compact desktop POS look
st.markdown("""
<style>
    .block-container {
        padding-top: 0.6rem;
        padding-bottom: 1rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }
    .stButton > button {
        width: 100%;
        padding: 0.2rem 0.3rem;
        font-size: 0.78rem;
        font-weight: 600;
        border-radius: 3px;
        height: 32px;
    }
    .summary-bar {
        background-color: #0b2d5b;
        color: white;
        padding: 8px 12px;
        border-radius: 4px;
        margin: 8px 0;
        font-size: 0.9rem;
    }
    .section-box {
        border: 1px solid #cbd5e1;
        border-radius: 4px;
        padding: 8px;
        background-color: #f8fafc;
        margin-bottom: 8px;
    }
    div[data-testid="stVerticalBlock"] > div {
        gap: 0.35rem;
    }
    label {
        font-size: 0.78rem !important;
        margin-bottom: 0px !important;
    }
</style>
""", unsafe_allow_html=True)

# ---------------- INITIALIZE SESSION STATE ----------------
if "shop" not in st.session_state:
    st.session_state.shop = {"name": "My Medical Shop", "phone": "9876543210", "gst": "33XXXXX0000X1Z5"}

if "medicines" not in st.session_state:
    st.session_state.medicines = [
        {"name": "Paracetamol 500mg", "schedule": "General", "rack": "R1", "batch": "B101", "expiry": "12/2027", "rate": 10.50, "stock": 90},
        {"name": "Amoxicillin 500mg", "schedule": "H", "rack": "R2", "batch": "A204", "expiry": "08/2027", "rate": 45.00, "stock": 50},
        {"name": "Azithromycin 500mg", "schedule": "H1", "rack": "R3", "batch": "Z309", "expiry": "05/2027", "rate": 120.00, "stock": 30},
    ]

if "cart" not in st.session_state: st.session_state.cart = []
if "bill_no" not in st.session_state: st.session_state.bill_no = 550
if "active_tab" not in st.session_state: st.session_state.active_tab = "POS / New Sale"
if "sales" not in st.session_state: st.session_state.sales = []
if "returns" not in st.session_state: st.session_state.returns = []
if "purchases" not in st.session_state: st.session_state.purchases = []
if "h1" not in st.session_state: st.session_state.h1 = []
if "customers" not in st.session_state: st.session_state.customers = []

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

st.markdown("<hr style='margin:6px 0;'>", unsafe_allow_html=True)

# ==========================================================
# 1. POS / NEW SALE (Exact match to your screenshot layout)
# ==========================================================
if st.session_state.active_tab == "POS / New Sale":
    left_col, right_col = st.columns([1.15, 2.85])

    with left_col:
        # Section A: New Sale & Prescription
        st.markdown("**New Sale & Prescription**")
        c1, c2 = st.columns(2)
        bill_no = c1.text_input("Bill No:", value=str(st.session_state.bill_no), disabled=True)
        bill_date = c2.text_input("Bill Date:", value=datetime.now().strftime("%d/%b/%Y"))

        c3, c4 = st.columns(2)
        mobile = c3.text_input("Mobile:")
        cust_name = c4.text_input("Name:")

        c5, c6 = st.columns(2)
        cust_type = c5.selectbox("Cust Type:", ["Regular", "VIP", "Credit"])
        doctor = c6.selectbox("Doctor:", ["DEFAULT", "Dr. Kumar", "Dr. Priya"])

        c7, c8 = st.columns(2)
        refill_days = c7.number_input("Refill Days:", min_value=0, value=30)
        rx_no = c8.text_input("Rx No:", value=f"RX-001")

        uploaded_rx = st.file_uploader("Attach Prescription", type=["jpg", "png", "pdf"], label_visibility="collapsed")

        # Section B: Total Items & Sub Total (Dark Blue Bar)
        total_items = len(st.session_state.cart)
        sub_total = sum(item["Amount"] for item in st.session_state.cart)
        st.markdown(f"""
            <div class="summary-bar">
                <div style="display:flex; justify-content:space-between;">
                    <span><b>Total Items:</b></span><span><b>{total_items}</b></span>
                </div>
                <div style="display:flex; justify-content:space-between; font-size:1.05rem;">
                    <span><b>Sub Total:</b></span><span><b>{sub_total:.2f}</b></span>
                </div>
            </div>
        """, unsafe_allow_html=True)

        # Section C: Item Scan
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
        qty = s5.number_input("Qty:", min_value=1, max_value=max(1, med["stock"]), value=1)
        rate = s6.number_input("Rate:", value=float(med["rate"]), format="%.2f")

        s7, s8 = st.columns(2)
        dis_pct = s7.number_input("Dis %:", value=0.0, format="%.2f")
        discount_amt = (qty * rate) * (dis_pct / 100)
        base_after_dis = (qty * rate) - discount_amt

        s9, s10 = st.columns(2)
        sgst = s9.number_input("SGST:", value=2.5, format="%.2f")
        cgst = s10.number_input("CGST:", value=2.5, format="%.2f")

        tax_amt = base_after_dis * ((sgst + cgst) / 100)
        final_total = base_after_dis + tax_amt

        s11, s12 = st.columns(2)
        s11.text_input("Total:", value=f"{final_total:.2f}", disabled=True)
        s12.text_input("Stock:", value=str(med["stock"]), disabled=True)

        st.caption(f"Discount: ₹{discount_amt:.2f} | GST: ₹{tax_amt:.2f}")

        b1, b2 = st.columns(2)
        if b1.button("➕ Add Item", type="primary"):
            st.session_state.cart.append({
                "S.No": len(st.session_state.cart) + 1,
                "Drug Name": med["name"],
                "Batch": batch,
                "Expiry": expiry,
                "Qty": qty,
                "Sales Rate": rate,
                "Amount": round(final_total, 2),
                "Schedule": schedule
            })
            st.rerun()

        if b2.button("Clear Bill"):
            st.session_state.cart = []
            st.rerun()

    with right_col:
        # Exact columns from your screenshot
        display_cols = ["S.No", "Drug Name", "Batch", "Expiry", "Qty", "Sales Rate", "Amount"]
        if st.session_state.cart:
            df_cart = pd.DataFrame(st.session_state.cart)[display_cols]
        else:
            df_cart = pd.DataFrame(columns=display_cols)

        st.dataframe(df_cart, use_container_width=True, hide_index=True, height=480)

        if st.session_state.cart:
            p1, p2, p3 = st.columns([1.5, 1, 1])
            pay_mode = p1.radio("Payment Mode:", ["Cash", "UPI", "Credit"], horizontal=True)
            if p2.button("Complete & Save Bill", type="primary"):
                for item in st.session_state.cart:
                    for m in st.session_state.medicines:
                        if m["name"] == item["Drug Name"]:
                            m["stock"] = max(0, m["stock"] - item["Qty"])
                    if item["Schedule"] in ["H", "H1"]:
                        st.session_state.h1.append({
                            "Date": bill_date, "Bill No": st.session_state.bill_no,
                            "Patient": cust_name or "Walk-in", "Doctor": doctor,
                            "Drug": item["Drug Name"], "Qty": item["Qty"], "Rx": rx_no
                        })
                st.session_state.sales.append({
                    "Bill No": st.session_state.bill_no, "Date": bill_date,
                    "Customer": cust_name or "Walk-in", "Mobile": mobile,
                    "Payment": pay_mode, "Total": round(sub_total, 2)
                })
                if mobile:
                    next_refill = (datetime.now() + timedelta(days=int(refill_days))).strftime("%d/%m/%Y")
                    st.session_state.customers.append({
                        "Name": cust_name or "Customer", "Mobile": mobile,
                        "Last Bill": st.session_state.bill_no, "Next Refill": next_refill
                    })
                st.session_state.bill_no += 1
                st.session_state.cart = []
                st.success("Bill Saved!")
                st.rerun()

# ==========================================================
# OTHER MODULES (All Active)
# ==========================================================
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
            st.success("Return saved & stock updated!")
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
            st.success("Purchase added to stock!")
    if st.session_state.purchases:
        st.dataframe(pd.DataFrame(st.session_state.purchases), use_container_width=True, hide_index=True)

elif st.session_state.active_tab == "Products Master":
    st.subheader("Products Master")
    st.dataframe(pd.DataFrame(st.session_state.medicines), use_container_width=True, hide_index=True)

elif st.session_state.active_tab == "Stock Inventory":
    st.subheader("Stock Inventory")
    st.dataframe(pd.DataFrame(st.session_state.medicines), use_container_width=True, hide_index=True)

elif st.session_state.active_tab == "Wanted List":
    st.subheader("Wanted List (Low Stock < 20)")
    low = [m for m in st.session_state.medicines if m["stock"] < 20]
    st.dataframe(pd.DataFrame(low), use_container_width=True, hide_index=True) if low else st.success("All stock levels OK!")

elif st.session_state.active_tab in ["Reports & A/c", "Daily Register", "Daily Cash", "Counter/Sale"]:
    st.subheader(st.session_state.active_tab)
    cash = sum(s["Total"] for s in st.session_state.sales if s["Payment"] == "Cash")
    upi = sum(s["Total"] for s in st.session_state.sales if s["Payment"] == "UPI")
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Sales", f"₹{sum(s['Total'] for s in st.session_state.sales):.2f}")
    c2.metric("Cash", f"₹{cash:.2f}")
    c3.metric("UPI", f"₹{upi:.2f}")
    if st.session_state.sales:
        st.dataframe(pd.DataFrame(st.session_state.sales), use_container_width=True, hide_index=True)

elif st.session_state.active_tab == "H1 Register":
    st.subheader("H1 Register")
    if st.session_state.h1:
        st.dataframe(pd.DataFrame(st.session_state.h1), use_container_width=True, hide_index=True)
    else:
        st.info("No Schedule H / H1 sales yet.")

elif st.session_state.active_tab == "Cust History":
    st.subheader("Customer History")
    if st.session_state.customers:
        st.dataframe(pd.DataFrame(st.session_state.customers), use_container_width=True, hide_index=True)
    else:
        st.info("No customer history yet.")

elif st.session_state.active_tab == "AI Support":
    st.subheader("AI Support")
    q = st.text_input("Ask about stock, expiry, or sales:")
    if q:
        st.info(f"Total Bills: {len(st.session_state.sales)} | Total Medicines: {len(st.session_state.medicines)}")

elif st.session_state.active_tab == "Settings":
    st.subheader("Settings")
    st.session_state.shop["name"] = st.text_input("Shop Name", value=st.session_state.shop["name"])
    st.session_state.shop["phone"] = st.text_input("Phone", value=st.session_state.shop["phone"])

elif st.session_state.active_tab == "Expiry Alerts":
    st.subheader("Expiry Alerts")
    st.dataframe(pd.DataFrame(st.session_state.medicines)[["name", "batch", "expiry", "stock"]], use_container_width=True, hide_index=True)

elif st.session_state.active_tab == "WhatsApp":
    st.subheader("Monthly Customer WhatsApp Reminder")
    for c in st.session_state.customers:
        msg = f"வணக்கம் {c['Name']}, உங்கள் மாதாந்திர மருந்துகள் மீண்டும் தேவைப்படும் நேரம் வந்துவிட்டது. - {st.session_state.shop['name']}"
        url = f"https://wa.me/91{c['Mobile']}?text={urllib.parse.quote(msg)}"
        st.markdown(f"- **{c['Name']}** ({c['Mobile']}) | Refill: {c['Next Refill']} → [Send WhatsApp]({url})")
