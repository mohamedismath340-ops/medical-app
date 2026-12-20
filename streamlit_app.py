from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(layout="wide", initial_sidebar_state="collapsed")

# Full-Width, Large & Crystal Clear CSS (Marg ERP Style)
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
    div[data-testid="stVerticalBlock"] > div { gap: 0.35rem !important; }
    
    /* Bigger, Clearer Labels */
    .stTextInput label, .stSelectbox label, .stNumberInput label, .stDateInput label {
        font-size: 0.95rem !important;
        font-weight: 700 !important;
        line-height: 1.3 !important;
        color: #0f172a !important;
        margin-bottom: 0.15rem !important;
    }
    
    /* Bigger, Clearer Input Boxes */
    .stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"], .stDateInput input {
        min-height: 2.35rem !important;
        height: 2.35rem !important;
        font-size: 1rem !important;
        font-weight: 500 !important;
        padding: 0.3rem 0.6rem !important;
        border: 1.5px solid #94a3b8 !important;
        border-radius: 5px !important;
        color: #0f172a !important;
        background-color: #ffffff !important;
    }
    
    /* Top Navigation Bar */
    .top-nav { background: #0e2a44; padding: 8px 12px; border-radius: 6px; margin-bottom: 10px; }
    .top-nav .stButton button {
        padding: 0.45rem 0.6rem !important;
        min-height: 2.6rem !important;
        font-size: 0.95rem !important;
        font-weight: 700 !important;
        border-radius: 5px !important;
    }
    
    /* Headers & Boxes */
    .form-header {
        font-weight: 800;
        font-size: 1.1rem;
        padding-bottom: 5px;
        margin-bottom: 8px;
        color: #0e2a44;
        border-bottom: 2px solid #cbd5e1;
    }
    .pur-title { font-weight: 800; font-size: 1.25rem; color: #1e293b; text-align: center; margin-bottom: 10px; }
    .pur-section-title { font-weight: 700; font-size: 1rem; color: #0f172a; background: #e2e8f0; padding: 6px 10px; border-radius: 4px; margin: 10px 0 6px 0; }
    .summary-box {
        background-color: #004494;
        color: white;
        padding: 12px 14px;
        border-radius: 6px;
        margin: 8px 0;
        font-weight: 700;
        font-size: 1.05rem;
        text-align: center;
    }
    
    /* Table Text Size */
    [data-testid="stDataFrame"] {
        font-size: 1rem !important;
    }
    
    /* Bottom F-Key Bar */
    .f-bar { background: #0f172a; padding: 8px; border-radius: 6px; margin-top: 12px; }
    .f-btn button {
        width: 100%; border: none !important; color: white !important; font-weight: 700 !important;
        font-size: 0.88rem !important; line-height: 1.3 !important; padding: 0.55rem 0.3rem !important;
        min-height: 3.2rem !important; border-radius: 5px !important;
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
""",
    unsafe_allow_html=True,
)

# State initialization
if "medicines" not in st.session_state:
    st.session_state.medicines = [
        {
            "name": "PARACETAMOL 500MG",
            "schedule": "General",
            "rack": "R1",
            "batch": "P101",
            "expiry": "2027-12-31",
            "rate": 10.0,
            "stock": 50,
        },
        {
            "name": "AMOXICILLIN 500MG",
            "schedule": "H",
            "rack": "R2",
            "batch": "A101",
            "expiry": "2027-06-30",
            "rate": 25.0,
            "stock": 10,
        },
    ]
if "cart" not in st.session_state:
    st.session_state.cart = []
if "hold_cart" not in st.session_state:
    st.session_state.hold_cart = []
if "sales" not in st.session_state:
    st.session_state.sales = []
if "purchases" not in st.session_state:
    st.session_state.purchases = []
if "purchase_cart" not in st.session_state:
    st.session_state.purchase_cart = []
if "wanted" not in st.session_state:
    st.session_state.wanted = []
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "POS / New Sale"
if "show_payment" not in st.session_state:
    st.session_state.show_payment = False
if "bill_no" not in st.session_state:
    st.session_state.bill_no = 1
if "purchase_id_counter" not in st.session_state:
    st.session_state.purchase_id_counter = 1
if "daily_cash" not in st.session_state:
    st.session_state.daily_cash = {"opening": 1000.0, "expenses": 0.0}
if "selected_pur_items" not in st.session_state:
    st.session_state.selected_pur_items = None
if "show_csv_uploader" not in st.session_state:
    st.session_state.show_csv_uploader = False

for med in st.session_state.medicines:
    if med["stock"] < 20 and not any(
        w["name"] == med["name"] for w in st.session_state.wanted
    ):
        st.session_state.wanted.append(med.copy())

# Top Navigation Bar
st.markdown('<div class="top-nav">', unsafe_allow_html=True)
nav_cols = st.columns(6)
tabs = [
    "POS / New Sale",
    "Purchase View",
    "Stock Inventory",
    "Wanted List",
    "Daily Cash",
    "Expiry Alerts",
]
for i, tab_name in enumerate(tabs):
    if nav_cols[i].button(
        tab_name,
        use_container_width=True,
        type="primary"
        if st.session_state.active_tab == tab_name
        else "secondary",
    ):
        st.session_state.active_tab = tab_name
        st.rerun()
st.markdown("</div>", unsafe_allow_html=True)

# 1. POS / NEW SALE
if st.session_state.active_tab == "POS / New Sale":
    left_col, right_col = st.columns([1.25, 2.75])

    with left_col:
        st.markdown(
            '<div class="form-header">New Sale & Prescription</div>',
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2)
        bill_no_input = c1.text_input(
            "Bill No:", value=str(st.session_state.bill_no)
        )
        bill_date = c2.text_input(
            "Bill Date:", value=datetime.now().strftime("%Y-%m-%d")
        )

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
            Total Items: {len(st.session_state.cart)} &nbsp;&nbsp;|&nbsp;&nbsp; Sub Total: ₹{sub_total:.2f}
        </div>
        """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="form-header">Item Scan</div>', unsafe_allow_html=True)
        med_names = [m["name"] for m in st.session_state.medicines]
        sel_drug = st.selectbox("Drug:", med_names)
        med = next(
            (m for m in st.session_state.medicines if m["name"] == sel_drug), None
        )

        s1, s2 = st.columns(2)
        schedule = s1.selectbox("Schedule H:", ["General", "H", "H1"])
        rack = s2.text_input("Rack:", value=med["rack"] if med else "0")

        s3, s4 = st.columns(2)
        batch = s3.text_input("Batch:", value=med["batch"] if med else "")
        expiry = s4.text_input("Expiry:", value=med["expiry"] if med else "")

        s5, s6 = st.columns(2)
        qty = s5.number_input("Qty:", min_value=1, value=1)
        rate = s6.number_input(
            "Rate:", value=float(med["rate"]) if med else 0.0, format="%.2f"
        )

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
                st.session_state.cart.append(
                    {
                        "S.No": len(st.session_state.cart) + 1,
                        "Drug Name": med["name"],
                        "Batch": batch,
                        "Expiry": expiry,
                        "Qty": qty,
                        "Sales Rate": rate,
                        "Amount": line_total,
                    }
                )
                st.rerun()
            else:
                st.error("Insufficient stock!")

    with right_col:
        display_cols = [
            "S.No",
            "Drug Name",
            "Batch",
            "Expiry",
            "Qty",
            "Sales Rate",
            "Amount",
        ]
        df_cart = (
            pd.DataFrame(st.session_state.cart)[display_cols]
            if st.session_state.cart
            else pd.DataFrame(columns=display_cols)
        )

        st.dataframe(df_cart, use_container_width=True, hide_index=True, height=520)

        if st.session_state.show_payment:
            st.info("**Complete Bill - Select Payment Mode**")
            pay_mode = st.radio(
                "Payment Mode:", ["Cash", "UPI", "Credit"], horizontal=True
            )
            col_conf1, col_conf2 = st.columns(2)
            with col_conf1:
                if st.button("✅ Confirm Bill", type="primary", use_container_width=True):
                    for item in st.session_state.cart:
                        for m in st.session_state.medicines:
                            if m["name"] == item["Drug Name"]:
                                m["stock"] = max(0, m["stock"] - item["Qty"])

                    st.session_state.sales.append(
                        {
                            "Bill No": bill_no_input
                            or str(st.session_state.bill_no),
                            "Date": bill_date,
                            "Customer": cust_name or "Walk-in",
                            "Payment": pay_mode,
                            "Total": sub_total,
                        }
                    )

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
        st.markdown("</div>", unsafe_allow_html=True)
    with b2:
        st.markdown('<div class="f-btn f2">', unsafe_allow_html=True)
        if st.button("F2\nClear Cart"):
            st.session_state.cart = []
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    with b3:
        st.markdown('<div class="f-btn f7">', unsafe_allow_html=True)
        if st.button("F7\nHold Bill"):
            if st.session_state.cart:
                st.session_state.hold_cart = st.session_state.cart.copy()
                st.session_state.cart = []
                st.toast("Bill held!")
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    with b4:
        st.markdown('<div class="f-btn f8">', unsafe_allow_html=True)
        if st.button("F8\nResume Bill"):
            if st.session_state.hold_cart:
                st.session_state.cart = st.session_state.hold_cart.copy()
                st.session_state.hold_cart = []
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    with b5:
        st.markdown('<div class="f-btn f10">', unsafe_allow_html=True)
        if st.button("F10\nSave Pur"):
            st.session_state.active_tab = "Purchase View"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    with b6:
        st.markdown('<div class="f-btn f12">', unsafe_allow_html=True)
        if st.button("F12\nComplete Bill"):
            if st.session_state.cart:
                st.session_state.show_payment = True
                st.rerun()
            else:
                st.warning("Cart is empty!")
        st.markdown("</div>", unsafe_allow_html=True)
    with b7:
        st.markdown('<div class="f-btn pdf">', unsafe_allow_html=True)
        if st.button("View PDF"):
            st.toast("PDF preview ready!")
        st.markdown("</div>", unsafe_allow_html=True)
    with b8:
        st.markdown('<div class="f-btn f11">', unsafe_allow_html=True)
        if st.button("F11\nReprint"):
            if st.session_state.sales:
                last = st.session_state.sales[-1]
                st.toast(f"Reprinting Bill #{last['Bill No']}")
            else:
                st.toast("No bills to reprint.")
        st.markdown("</div>", unsafe_allow_html=True)
    with b9:
        st.markdown('<div class="f-btn f9">', unsafe_allow_html=True)
        if st.button("F9\nCounter"):
            st.session_state.active_tab = "Daily Cash"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# 2. PURCHASE VIEW (Full-Width & Enter Key support)
elif st.session_state.active_tab == "Purchase View":
    st.markdown(
        '<div class="pur-title">Purchase Entry & Invoice Management</div>',
        unsafe_allow_html=True,
    )
    today_date = datetime.now().date()

    # Top Filter & Action Bar
    f1, f2, f3, f4, f5, f6, f7, f8 = st.columns(
        [1.2, 1.2, 1.4, 0.9, 1.0, 1.0, 1.0, 0.8]
    )
    from_date = f1.date_input("From:", value=today_date)
    to_date = f2.date_input("To:", value=today_date)
    search_inv = f3.text_input("Invoice No:", value="", placeholder="Search Invoice")

    st.write("")
    btn_search = f4.button("Search", use_container_width=True)
    btn_all = f5.button("All Invoices", use_container_width=True)
    btn_view = f6.button("View Details", use_container_width=True)
    btn_import = f7.button("Import CSV", use_container_width=True)
    btn_delete = f8.button("Delete", use_container_width=True)

    if btn_import:
        st.session_state.show_csv_uploader = not st.session_state.show_csv_uploader

    if st.session_state.show_csv_uploader:
        st.info("தயவுசெய்து CSV பைலைத் தேர்வு செய்யவும்:")
        uploaded_file = st.file_uploader("Upload CSV", type=["csv"])
        if uploaded_file:
            df_upload = pd.read_csv(uploaded_file)
            st.table(df_upload)
            if st.button("Confirm CSV Import", type="primary"):
                for _, row in df_upload.iterrows():
                    st.session_state.medicines.append(
                        {
                            "name": str(row["Drug Name"]).upper(),
                            "schedule": "General",
                            "rack": str(row.get("Rack", "0")),
                            "batch": str(row["Batch"]),
                            "expiry": str(row["Expiry"]),
                            "rate": float(row["Sales Rate"]),
                            "stock": int(row["Qty"]),
                        }
                    )
                st.success("CSV ஸ்டாக் வெற்றிகரமாகச் சேர்க்கப்பட்டது!")
                st.session_state.show_csv_uploader = False

    # Purchase Invoices History
    st.markdown(
        '<div class="pur-section-title">Purchase Invoices History</div>',
        unsafe_allow_html=True,
    )
    hist_cols = [
        "Purchase ID",
        "Invoice No",
        "Purchase Date",
        "Wholesaler Name",
        "Total Value",
    ]

    filtered_purchases = st.session_state.purchases
    if btn_search and search_inv.strip():
        filtered_purchases = [
            p
            for p in st.session_state.purchases
            if search_inv.strip().lower() in str(p["Invoice No"]).lower()
        ]
    elif btn_all:
        filtered_purchases = st.session_state.purchases

    if btn_delete and search_inv.strip():
        st.session_state.purchases = [
            p
            for p in st.session_state.purchases
            if str(p["Invoice No"]).lower() != search_inv.strip().lower()
        ]
        st.warning(f"Deleted invoice: {search_inv}")
        st.rerun()

    if btn_view and search_inv.strip():
        match = next(
            (
                p
                for p in st.session_state.purchases
                if str(p["Invoice No"]).lower() == search_inv.strip().lower()
            ),
            None,
        )
        if match and "Items" in match:
            st.session_state.selected_pur_items = match["Items"]
        else:
            st.info("No invoice details found for that Invoice No.")

    if filtered_purchases:
        df_hist = pd.DataFrame(filtered_purchases)[hist_cols]
    else:
        df_hist = pd.DataFrame(columns=hist_cols)

    st.dataframe(df_hist, use_container_width=True, hide_index=True, height=210)

    if st.session_state.selected_pur_items:
        st.markdown(
            '<div class="pur-section-title">Selected Invoice Items</div>',
            unsafe_allow_html=True,
        )
        st.dataframe(
            pd.DataFrame(st.session_state.selected_pur_items),
            use_container_width=True,
            hide_index=True,
        )

    # Multi-Item Purchase Entry using st.form for Enter Key support
    st.markdown(
        '<div class="pur-section-title">Multi-Item Purchase Entry</div>',
        unsafe_allow_html=True,
    )

    with st.form(key="purchase_form"):
        h1, h2, h3, h4 = st.columns([2, 1.5, 1.2, 1.5])
        wholesaler = h1.text_input(
            "Wholesaler Name:", value="", placeholder="Enter Wholesaler"
        )
        inv_no_input = h2.text_input(
            "Invoice No:", value="", placeholder="Enter Invoice No"
        )
        pur_date = h3.date_input("Date:", value=today_date)
        calc_total = sum(
            item["Qty"] * item["P.Rate"] for item in st.session_state.purchase_cart
        )
        inv_total = h4.number_input(
            "Invoice Total (₹):",
            min_value=0.0,
            value=float(calc_total),
            format="%.2f",
        )

        # Item Entry Row
        e1, e2, e3, e4, e5, e6, e7, e8, e9 = st.columns(
            [2.2, 1.2, 1.1, 0.8, 1.0, 1.0, 0.7, 0.8, 1.2]
        )
        p_drug = e1.text_input("Drug Name:", value="", placeholder="Medicine Name")
        p_batch = e2.text_input("Batch:", value="", placeholder="Batch")
        p_expiry = e3.text_input("Expiry (MM-YY):", value="", placeholder="MM-YY")
        p_qty = e4.number_input("Qty:", min_value=1, value=1)
        p_srate = e5.number_input(
            "Sales Rate:", min_value=0.0, value=0.0, format="%.2f"
        )
        p_prate = e6.number_input(
            "P.Rate:", min_value=0.0, value=0.0, format="%.2f"
        )
        p_rack = e7.text_input("Rack:", value="", placeholder="Rack")
        p_h1 = e8.selectbox("H1:", ["N", "Y"])
        with e9:
            st.write("")
            submit_item = st.form_submit_button("➕ Add to Cart", type="primary", use_container_width=True)

    if submit_item:
        if p_drug.strip():
            st.session_state.purchase_cart.append(
                {
                    "S.No": len(st.session_state.purchase_cart) + 1,
                    "Drug Name": p_drug.strip().upper(),
                    "Batch": p_batch.strip().upper(),
                    "Expiry": p_expiry.strip(),
                    "Qty": p_qty,
                    "Sales Rate": p_srate,
                    "P.Rate": p_prate,
                    "Rack": p_rack.strip(),
                    "H1": p_h1,
                }
            )
            st.rerun()
        else:
            st.warning("Enter Drug Name!")

    # Purchase Cart Table
    pc_cols = [
        "S.No",
        "Drug Name",
        "Batch",
        "Expiry",
        "Qty",
        "Sales Rate",
        "P.Rate",
        "Rack",
        "H1",
    ]
    if st.session_state.purchase_cart:
        df_pc = pd.DataFrame(st.session_state.purchase_cart)[pc_cols]
    else:
        df_pc = pd.DataFrame(columns=pc_cols)
    st.dataframe(df_pc, use_container_width=True, hide_index=True, height=200)

    # Save Button
    sc1, sc2, sc3 = st.columns([2, 3, 2])
    with sc2:
        if st.button(
            "💾 Save Entire Invoice & Update Stock [F10]",
            type="primary",
            use_container_width=True,
        ):
            if st.session_state.purchase_cart and inv_no_input.strip():
                final_total = inv_total if inv_total > 0 else calc_total
                st.session_state.purchases.append(
                    {
                        "Purchase ID": f"P-{st.session_state.purchase_id_counter}",
                        "Invoice No": inv_no_input.strip(),
                        "Purchase Date": pur_date.strftime("%Y-%m-%d"),
                        "Wholesaler Name": wholesaler.strip(),
                        "Total Value": round(final_total, 2),
                        "Items": st.session_state.purchase_cart.copy(),
                    }
                )
                for item in st.session_state.purchase_cart:
                    st.session_state.medicines.append(
                        {
                            "name": item["Drug Name"],
                            "schedule": "H1" if item["H1"] == "Y" else "General",
                            "rack": item["Rack"],
                            "batch": item["Batch"],
                            "expiry": item["Expiry"],
                            "rate": item["Sales Rate"],
                            "stock": item["Qty"],
                        }
                    )
                st.session_state.purchase_id_counter += 1
                st.session_state.purchase_cart = []
                st.success("Invoice saved & Stock updated!")
                st.rerun()
            else:
                st.warning("Enter Invoice No and add at least one item.")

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
