from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(layout="wide")

# CSS for Pharmacy Layout
st.markdown(
    """
<style>
    header[data-testid="stHeader"] { visibility: hidden; }
    .top-nav { display: flex; gap: 10px; background: #0e2a44; padding: 10px; border-radius: 5px; margin-bottom: 15px; }
    .summary-box { background-color: #0c3866; color: white; padding: 10px; border-radius: 5px; margin-top: 10px; margin-bottom: 10px; font-weight: bold; }
    .form-header { font-weight: bold; font-size: 1.1rem; border-bottom: 1px solid #ccc; padding-bottom: 5px; margin-bottom: 10px; }
    .fk-bar { display: flex; gap: 5px; background: #2f3542; padding: 10px; border-radius: 5px; margin-top: 15px; }
    .fk-btn { flex: 1; background: #57606f; color: white; border: none; padding: 8px; border-radius: 3px; font-weight: bold; font-size: 0.9rem; text-align: center; }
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
if "sales" not in st.session_state:
    st.session_state.sales = []
if "wanted" not in st.session_state:
    st.session_state.wanted = []
if "purchases" not in st.session_state:
    st.session_state.purchases = []
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "POS / New Sale"
if "bill_no" not in st.session_state:
    st.session_state.bill_no = 551
if "show_payment" not in st.session_state:
    st.session_state.show_payment = False
if "payment_mode" not in st.session_state:
    st.session_state.payment_mode = "Cash"

# Navigation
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
        type="primary"
        if st.session_state.active_tab == tab_name
        else "secondary",
    ):
        st.session_state.active_tab = tab_name
        st.rerun()
st.markdown("</div>", unsafe_allow_html=True)

# 1. POS / NEW SALE (Pharmacy UI)
if st.session_state.active_tab == "POS / New Sale":
    left_col, right_col = st.columns([1.2, 2.8])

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

        mobile = st.text_input("Mobile:")
        cust_name = st.text_input("Name:")

        c3, c4 = st.columns(2)
        cust_type = c3.selectbox("Cust Type:", ["Regular", "VIP", "Credit"])
        doctor = c4.selectbox("Doctor:", ["DEFAULT", "Dr. A", "Dr. B"])

        c5, c6 = st.columns(2)
        refill_days = c5.number_input("Refill Days:", min_value=0, value=30)
        rx_no = c6.text_input("Rx No:")

        st.button("Attach Prescription", use_container_width=True)

        # Summary Box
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

        # Item Scan
        st.markdown(
            '<div class="form-header">Item Scan</div>', unsafe_allow_html=True
        )
        med_names = [m["name"] for m in st.session_state.medicines]
        sel_drug = st.selectbox("Drug:", med_names)
        med = next(
            (m for m in st.session_state.medicines if m["name"] == sel_drug),
            None,
        )

        s1, s2 = st.columns(2)
        schedule = s1.selectbox("Schedule H:", ["General", "H", "H1"])
        rack = s2.text_input("Rack:", value=med["rack"] if med else "")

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

        s9, s10 = st.columns(2)
        s9.text_input("SGST:", value="2.5", disabled=True)
        s10.text_input("CGST:", value="2.5", disabled=True)

        s11, s12 = st.columns(2)
        s11.text_input("Discount:", value="0.00", disabled=True)
        s12.text_input(
            "Stock:", value=str(med["stock"]) if med else "0", disabled=True
        )

        if st.button("Add Item", type="primary", use_container_width=True):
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
        if st.session_state.cart:
            df_cart = pd.DataFrame(st.session_state.cart)[display_cols]
        else:
            df_cart = pd.DataFrame(columns=display_cols)

        st.dataframe(df_cart, use_container_width=True, hide_index=True)

        if st.session_state.show_payment:
            st.warning("Select Payment Mode to Complete Bill:")
            pay_mode = st.radio(
                "Payment Options:", ["Cash", "UPI", "Credit"], horizontal=True
            )
            if st.button("Confirm Bill", type="primary"):
                for item in st.session_state.cart:
                    for m in st.session_state.medicines:
                        if m["name"] == item["Drug Name"]:
                            m["stock"] = max(0, m["stock"] - item["Qty"])

                st.session_state.sales.append(
                    {
                        "Bill No": bill_no_input,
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

        # F-Key Bar
        st.markdown('<div class="fk-bar">', unsafe_allow_html=True)
        st.markdown('<div class="fk-btn">F1 New</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="fk-btn">F2 Clear</div>', unsafe_allow_html=True
        )
        st.markdown('<div class="fk-btn">F3</div>', unsafe_allow_html=True)
        st.markdown('<div class="fk-btn">F4</div>', unsafe_allow_html=True)
        st.markdown('<div class="fk-btn">F5</div>', unsafe_allow_html=True)
        st.markdown('<div class="fk-btn">F6</div>', unsafe_allow_html=True)
        st.markdown('<div class="fk-btn">F7</div>', unsafe_allow_html=True)
        st.markdown('<div class="fk-btn">F8</div>', unsafe_allow_html=True)
        st.markdown('<div class="fk-btn">F9</div>', unsafe_allow_html=True)
        st.markdown('<div class="fk-btn">F10</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="fk-btn">F11 Re-print</div>', unsafe_allow_html=True
        )

        if st.button("F12 Complete", type="primary", use_container_width=True):
            if st.session_state.cart:
                st.session_state.show_payment = True
                st.rerun()
            else:
                st.error("Cart is empty!")
        st.markdown("</div>", unsafe_allow_html=True)

# Other tabs kept functional
