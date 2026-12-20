from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Medical Shop POS", layout="wide")

# UI styling
st.markdown("""
<style>
    header[data-testid="stHeader"] { height: 0rem; visibility: hidden; }
    .block-container { padding-top: 1rem; padding-left: 1.5rem; padding-right: 1.5rem; }
    .stTextInput input, .stNumberInput input { height: 2.5rem; font-size: 1rem; }
</style>
""", unsafe_allow_html=True)

# FRESH INITIATION
if "shop" not in st.session_state:
    st.session_state.shop = {"name": "My Medical Shop", "phone": "9876543210"}

if "medicines" not in st.session_state:
    st.session_state.medicines = [
        {"name": "Paracetamol 500mg", "batch": "P101", "expiry": "12/2028", "rate": 10.0, "stock": 100},
        {"name": "Amoxicillin 500mg", "batch": "A101", "expiry": "06/2028", "rate": 25.0, "stock": 50},
    ]

if "cart" not in st.session_state: st.session_state.cart = []
if "bill_no" not in st.session_state: st.session_state.bill_no = 1
if "active_tab" not in st.session_state: st.session_state.active_tab = "POS / New Sale"
if "sales" not in st.session_state: st.session_state.sales = []
if "purchases" not in st.session_state: st.session_state.purchases = []

# NAVIGATION
tab = st.sidebar.radio("Module", ["POS / New Sale", "Purchase View", "Products Master", "Wanted List", "Daily Cash", "Expiry Alerts"])
st.session_state.active_tab = tab

# 1. POS / NEW SALE
if tab == "POS / New Sale":
    st.header(f"Bill No: {st.session_state.bill_no}")
    
    left, right = st.columns([1.5, 2.5])
    
    with left:
        with st.form("pos_form", clear_on_submit=False):
            st.subheader("Add Medicine")
            med_names = [m["name"] for m in st.session_state.medicines]
            selected_drug = st.selectbox("Select Drug:", med_names)
            
            med = next(m for m in st.session_state.medicines if m["name"] == selected_drug)
            
            qty = st.number_input("Qty:", min_value=1, value=1)
            rate = st.number_input("Rate (₹):", value=float(med["rate"]), format="%.2f")
            
            line_total = qty * rate
            st.info(f"Line Total: ₹{line_total:.2f}")
            
            if st.form_submit_button("Add to Bill"):
                if med["stock"] < qty:
                    st.error("Insufficient Stock!")
                else:
                    st.session_state.cart.append({
                        "Drug": med["name"], "Batch": med["batch"], "Expiry": med["expiry"],
                        "Qty": qty, "Rate": rate, "Total": line_total
                    })
                    st.rerun()

    with right:
        st.subheader("Current Bill")
        if st.session_state.cart:
            df_cart = pd.DataFrame(st.session_state.cart)
            st.table(df_cart)
            
            grand_total = sum(item["Total"] for item in st.session_state.cart)
            st.metric("Grand Total", f"₹{grand_total:.2f}")
            
            pay_mode = st.radio("Payment Mode:", ["Cash", "UPI", "Credit"], horizontal=True)
            
            if st.button("Complete Bill & Print (F12)", type="primary"):
                for item in st.session_state.cart:
                    for m in st.session_state.medicines:
                        if m["name"] == item["Drug"]:
                            m["stock"] -= item["Qty"]
                            
                st.session_state.sales.append({
                    "Bill No": st.session_state.bill_no,
                    "Date": datetime.now().strftime("%Y-%m-%d"),
                    "Customer": "Walk-in",
                    "Payment": pay_mode,
                    "Total": grand_total
                })
                
                st.session_state.bill_no += 1
                st.session_state.cart = []
                st.rerun()
        else:
            st.write("Cart empty.")

# 2. PURCHASE VIEW (Add Stock)
elif tab == "Purchase View":
    st.header("Purchase Entry & Inventory Update")
    with st.form("purchase_form", clear_on_submit=True):
        distributor = st.text_input("Distributor Name")
        p_drug = st.text_input("Drug Name")
        p_batch = st.text_input("Batch No")
        p_exp = st.text_input("Expiry Date (MM/YYYY)")
        p_qty = st.number_input("Purchase Qty", min_value=1, value=10)
        p_rate = st.number_input("Sales Rate (₹)", value=10.0, format="%.2f")
        
        if st.form_submit_button("Save & Update Stock"):
            # Update existing or add new
            found = False
            for m in st.session_state.medicines:
                if m["name"].lower() == p_drug.lower():
                    m["stock"] += p_qty
                    m["rate"] = p_rate
                    found = True
                    break
            if not found:
                st.session_state.medicines.append({
                    "name": p_drug.upper(), "batch": p_batch, "expiry": p_exp,
                    "rate": p_rate, "stock": p_qty
                })
            
            st.session_state.purchases.append({
                "Date": datetime.now().strftime("%Y-%m-%d"),
                "Distributor": distributor,
                "Drug": p_drug.upper(),
                "Qty": p_qty,
                "Rate": p_rate
            })
            st.success("Stock Updated Successfully!")
            st.rerun()

    st.subheader("Purchase History")
    if st.session_state.purchases:
        st.table(pd.DataFrame(st.session_state.purchases))

# 3. PRODUCTS MASTER
elif tab == "Products Master":
    st.header("Stock Inventory")
    st.table(pd.DataFrame(st.session_state.medicines))

# 4. WANTED LIST
elif tab == "Wanted List":
    st.header("Wanted List (Low Stock)")
    low_stock = [m for m in st.session_state.medicines if m["stock"] < 20]
    if low_stock:
        st.table(pd.DataFrame(low_stock))
    else:
        st.write("All stocks are sufficient!")

# 5. DAILY CASH
elif tab == "Daily Cash":
    st.header("Daily Cash Report")
    if st.session_state.sales:
        df_sales = pd.DataFrame(st.session_state.sales)
        st.table(df_sales)
        st.metric("Total Sales", f"₹{sum(s['Total'] for s in st.session_state.sales):.2f}")
    else:
        st.write("No sales today.")

# 6. EXPIRY ALERTS
elif tab == "Expiry Alerts":
    st.header("Expiry Check")
    st.table(pd.DataFrame(st.session_state.medicines)[["name", "batch", "expiry", "stock"]])
