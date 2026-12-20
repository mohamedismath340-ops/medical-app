import streamlit as st
import pandas as pd
from datetime import datetime

# Page Configuration (Wide layout to match the POS screen)
st.set_page_config(page_title="Medical Shop POS System", layout="wide")

# Custom CSS for compact POS look
st.markdown("""
<style>
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
    }
    .stButton > button {
        width: 100%;
        padding: 0.25rem 0.5rem;
        font-size: 0.85rem;
        border-radius: 4px;
    }
    .top-bar {
        background-color: #1f4e78;
        color: white;
        padding: 6px 12px;
        border-radius: 4px;
        font-size: 0.85rem;
        margin-bottom: 6px;
    }
    .alert-bar {
        background-color: #f8d7da;
        color: #721c24;
        padding: 4px 12px;
        border-radius: 4px;
        font-size: 0.82rem;
        font-weight: bold;
        margin-bottom: 10px;
        text-align: center;
    }
    .summary-box {
        background-color: #1f4e78;
        color: white;
        padding: 10px;
        border-radius: 5px;
        margin-top: 8px;
        margin-bottom: 8px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State
if "medicines" not in st.session_state:
    st.session_state.medicines = [
        {"name": "Paracetamol 500mg", "schedule": "General", "batch": "B101", "expiry": "12/2027", "pack": 10, "rate": 10.50, "stock": 90},
        {"name": "Amoxicillin 500mg", "schedule": "H", "batch": "A204", "expiry": "08/2027", "pack": 10, "rate": 45.00, "stock": 50},
        {"name": "Azithromycin 500mg", "schedule": "H", "batch": "Z309", "expiry": "05/2027", "pack": 5, "rate": 120.00, "stock": 30},
    ]

if "cart" not in st.session_state:
    st.session_state.cart = []

if "bill_no" not in st.session_state:
    st.session_state.bill_no = 101

if "active_tab" not in st.session_state:
    st.session_state.active_tab = "POS / New Sale"

if "sales_history" not in st.session_state:
    st.session_state.sales_history = []

# Top Status Bar
st.markdown(
    f"""
    <div class="top-bar">
        <b>Today's Bills:</b> {len(st.session_state.sales_history)} &nbsp;|&nbsp;
        <b>Total Sales:</b> ₹{sum(s['Total'] for s in st.session_state.sales_history):.2f} &nbsp;|&nbsp;
        <b>Mode:</b> Online &nbsp;|&nbsp;
        <b>System:</b> ACTIVE
    </div>
    <div class="alert-bar">
        LIVE ALERTS: Low Stock Items: {sum(1 for m in st.session_state.medicines if m['stock'] < 20)} &nbsp;|&nbsp;
        Expired Items: 0 &nbsp;|&nbsp;
        Near Expiry (90 Days): 0 &nbsp;|&nbsp;
        License Valid Till: Lifetime
    </div>
    """,
    unsafe_allow_html=True
)

# Top Navigation Menu (2 Rows matching the reference)
row1_tabs = ["POS / New Sale", "Return", "Purchase", "Products Master", "Stock Inventory", "Wanted List", "Reports & GST", "H1 Register"]
row2_tabs = ["Daily Report", "Daily Cash", "Cust History", "AI Support", "Settings", "Expiry Alerts", "WhatsApp", "Counter/Sale"]

cols1 = st.columns(len(row1_tabs))
for i, tab in enumerate(row1_tabs):
    btn_type = "primary" if st.session_state.active_tab == tab else "secondary"
    if cols1[i].button(tab, key=f"r1_{tab}", type=btn_type):
        st.session_state.active_tab = tab
        st.rerun()

cols2 = st.columns(len(row2_tabs))
for i, tab in enumerate(row2_tabs):
    btn_type = "primary" if st.session_state.active_tab == tab else "secondary"
    if cols2[i].button(tab, key=f"r2_{tab}", type=btn_type):
        st.session_state.active_tab = tab
        st.rerun()

st.divider()

# --- MAIN PAGE: POS / NEW SALE ---
if st.session_state.active_tab == "POS / New Sale":
    left_col, right_col = st.columns([1.2, 2.8])

    with left_col:
        st.markdown("#### New Sale & Prescription")
        c1, c2 = st.columns(2)
        bill_no = c1.text_input("Bill No:", value=str(st.session_state.bill_no), disabled=True)
        bill_date = c2.text_input("Bill Date:", value=datetime.now().strftime("%d/%m/%Y"))

        c3, c4 = st.columns(2)
        mobile = c3.text_input("Mobile:")
        cust_name = c4.text_input("Name:")

        c5, c6 = st.columns(2)
        cust_type = c5.selectbox("Cust Type:", ["Regular", "VIP", "Credit"])
        doctor = c6.selectbox("Doctor:", ["DEFAULT", "Dr. Kumar", "Dr. Priya"])

        c7, c8 = st.columns(2)
        refill_days = c7.number_input("Refill Days:", min_value=0, value=30)
        rx_no = c8.text_input("Rx No:", value=f"RX-{st.session_state.bill_no}")

        # Calculate Totals
        total_items = len(st.session_state.cart)
        sub_total = sum(item["Amount"] for item in st.session_state.cart)

        st.markdown(
            f"""
            <div class="summary-box">
                <div style="display:flex; justify-content:space-between;">
                    <span><b>Total Items:</b></span><span>{total_items}</span>
                </div>
                <div style="display:flex; justify-content:space-between; font-size:1.1rem;">
                    <span><b>Sub Total:</b></span><span>₹{sub_total:.2f}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Quick Scan / Add Item
        st.markdown("#### Quick Scan / Add Drug")
        med_names = [m["name"] for m in st.session_state.medicines]
        selected_name = st.selectbox("Drug:", med_names)
        med = next(m for m in st.session_state.medicines if m["name"] == selected_name)

        q1, q2 = st.columns(2)
        schedule = q1.selectbox("Schedule H:", ["General", "H", "H1"], index=["General", "H", "H1"].index(med["schedule"]))
        pack = q2.number_input("Pack:", value=med["pack"], min_value=1)

        q3, q4 = st.columns(2)
        batch = q3.text_input("Batch:", value=med["batch"])
        expiry = q4.text_input("Expiry:", value=med["expiry"])

        q5, q6 = st.columns(2)
        qty = q5.number_input("Qty:", min_value=1, max_value=max(1, med["stock"]), value=1)
        rate = q6.number_input("Rate:", value=float(med["rate"]), format="%.2f")

        q7, q8 = st.columns(2)
        tax_pct = q7.number_input("Tax %:", value=5.0, format="%.2f")
        discount = q8.number_input("Discount %:", value=0.0, format="%.2f")

        sgst = tax_pct / 2
        cgst = tax_pct / 2
        base_amt = qty * rate
        disc_amt = base_amt * (discount / 100)
        taxable = base_amt - disc_amt
        t_amt = taxable + (taxable * (tax_pct / 100))

        st.caption(f"SGST: {sgst:.2f}% | CGST: {cgst:.2f}% | Stock: {med['stock']} | T.Amt: ₹{t_amt:.2f}")

        b1, b2 = st.columns(2)
        if b1.button("Add to Bill", type="primary"):
            st.session_state.cart.append({
                "S.No": len(st.session_state.cart) + 1,
                "Drug Name": med["name"],
                "Batch": batch,
                "Expiry": expiry,
                "Qty": qty,
                "Sale Rate": rate,
                "Amount": round(t_amt, 2)
            })
            st.rerun()

        if b2.button("Clear Bill"):
            st.session_state.cart = []
            st.rerun()

    with right_col:
        st.markdown("#### Bill Items")
        if st.session_state.cart:
            df_cart = pd.DataFrame(st.session_state.cart)
            st.dataframe(df_cart, use_container_width=True, hide_index=True, height=400)

            s1, s2, s3 = st.columns([2, 1, 1])
            s1.success(f"**Grand Total: ₹{sub_total:.2f}**")
            if s2.button("Complete Sale", type="primary"):
                # Reduce stock
                for item in st.session_state.cart:
                    for m in st.session_state.medicines:
                        if m["name"] == item["Drug Name"]:
                            m["stock"] = max(0, m["stock"] - item["Qty"])
                # Save history
                st.session_state.sales_history.append({
                    "Bill No": st.session_state.bill_no,
                    "Date": bill_date,
                    "Customer": cust_name or "Walk-in",
                    "Items": len(st.session_state.cart),
                    "Total": round(sub_total, 2)
                })
                st.session_state.bill_no += 1
                st.session_state.cart = []
                st.success("Bill Saved Successfully!")
                st.rerun()
        else:
            # Empty table with exact columns
            empty_df = pd.DataFrame(columns=["S.No", "Drug Name", "Batch", "Expiry", "Qty", "Sale Rate", "Amount"])
            st.dataframe(empty_df, use_container_width=True, hide_index=True, height=400)

# --- STOCK INVENTORY ---
elif st.session_state.active_tab == "Stock Inventory":
    st.subheader("Stock Inventory")
    df_stock = pd.DataFrame(st.session_state.medicines)
    st.dataframe(df_stock, use_container_width=True, hide_index=True)

# --- PRODUCTS MASTER (Add new medicine) ---
elif st.session_state.active_tab == "Products Master":
    st.subheader("Add New Product")
    with st.form("add_med_form"):
        p1, p2, p3 = st.columns(3)
        new_name = p1.text_input("Drug Name")
        new_sched = p2.selectbox("Schedule", ["General", "H", "H1"])
        new_batch = p3.text_input("Batch")

        p4, p5, p6, p7 = st.columns(4)
        new_exp = p4.text_input("Expiry (MM/YYYY)")
        new_pack = p5.number_input("Pack", min_value=1, value=10)
        new_rate = p6.number_input("Sale Rate (₹)", min_value=0.0, format="%.2f")
        new_stock = p7.number_input("Stock", min_value=0, value=10)

        if st.form_submit_button("Save Product", type="primary"):
            if new_name:
                st.session_state.medicines.append({
                    "name": new_name,
                    "schedule": new_sched,
                    "batch": new_batch,
                    "expiry": new_exp,
                    "pack": int(new_pack),
                    "rate": float(new_rate),
                    "stock": int(new_stock)
                })
                st.success(f"{new_name} added!")
            else:
                st.warning("Enter Drug Name.")

# --- DAILY REPORT ---
elif st.session_state.active_tab == "Daily Report":
    st.subheader("Daily Sales Report")
    if st.session_state.sales_history:
        st.dataframe(pd.DataFrame(st.session_state.sales_history), use_container_width=True, hide_index=True)
    else:
        st.info("No sales recorded yet.")

# --- OTHER TABS (Placeholder ready to expand) ---
else:
    st.subheader(st.session_state.active_tab)
    st.info(f"{st.session_state.active_tab} module is ready. Tell me what exact fields you want here!")
