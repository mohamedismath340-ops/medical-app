import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(layout="wide")

# CSS for styling
st.markdown("""
<style>
    header[data-testid="stHeader"] { visibility: hidden; }
    .main { padding: 0.5rem; }
    .top-nav { display: flex; gap: 10px; background: #0e2a44; padding: 10px; border-radius: 5px; margin-bottom: 10px; }
    .top-nav button { background: none; border: none; color: white; font-weight: bold; cursor: pointer; }
    .top-nav button:hover { color: #88cffa; }
</style>
""", unsafe_allow_html=True)

# State initialization
if "medicines" not in st.session_state:
    st.session_state.medicines = [
        {"name": "Paracetamol 500mg", "batch": "P101", "rate": 10.0, "stock": 100},
        {"name": "Amoxicillin 500mg", "batch": "A101", "rate": 25.0, "stock": 50},
    ]
if "cart" not in st.session_state: st.session_state.cart = []
if "bill_no" not in st.session_state: st.session_state.bill_no = 1
if "sales" not in st.session_state: st.session_state.sales = []

# Top Navigation Bar
st.markdown("""
<div class="top-nav">
    <button>POS / New Sale</button>
    <button>Purchase View</button>
    <button>Stock Inventory</button>
    <button>Wanted List</button>
    <button>Daily Cash</button>
    <button>Expiry Alerts</button>
</div>
""", unsafe_allow_html=True)

# Sidebar for Quick Filters / Sub-actions
with st.sidebar:
    st.header("Quick Actions")
    filter_drug = st.text_input("Filter Medicine")
    if st.button("Refresh Stock"):
        st.rerun()

# Main POS Layout
col1, col2 = st.columns([1.5, 2.5])

with col1:
    st.subheader(f"Bill No: {st.session_state.bill_no}")
    with st.form("pos_form"):
        med_names = [m["name"] for m in st.session_state.medicines]
        if filter_drug:
            med_names = [m for m in med_names if filter_drug.lower() in m.lower()]
        
        selected_drug = st.selectbox("Select Drug", med_names)
        if selected_drug:
            med = next((m for m in st.session_state.medicines if m["name"] == selected_drug), None)
            
            qty = st.number_input("Qty", min_value=1, value=1)
            rate = st.number_input("Rate", value=float(med["rate"]))
            
            if st.form_submit_button("Add to Bill"):
                st.session_state.cart.append({
                    "Drug": med["name"], "Qty": qty, "Rate": rate, "Total": qty * rate
                })
                st.rerun()
        else:
            st.warning("இந்தப் பெயரில் மருந்து இல்லை!")
            st.form_submit_button("Add to Bill", disabled=True)

with col2:
    st.subheader("Current Bill")
    if st.session_state.cart:
        df = pd.DataFrame(st.session_state.cart)
        st.table(df)
        total = df["Total"].sum()
        st.metric("Grand Total", f"₹{total:.2f}")
        
        if st.button("Complete Bill & Print (F12)"):
            st.session_state.sales.append({
                "Bill No": st.session_state.bill_no,
                "Date": datetime.now().strftime("%Y-%m-%d"),
                "Total": total
            })
            st.session_state.bill_no += 1
            st.session_state.cart = []
            st.rerun()
    else:
        st.write("Cart is empty")
