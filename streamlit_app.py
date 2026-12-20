import io
from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(layout="wide")

# CSS for styling
st.markdown("""
<style>
    header[data-testid="stHeader"] { visibility: hidden; }
    .top-nav { display: flex; gap: 10px; background: #0e2a44; padding: 10px; border-radius: 5px; margin-bottom: 10px; }
</style>
""", unsafe_allow_html=True)

# State initialization
if "medicines" not in st.session_state:
    st.session_state.medicines = [
        {"name": "PARACETAMOL 500MG", "batch": "P101", "expiry": "2027-12-31", "rate": 10.0, "stock": 50},
        {"name": "AMOXICILLIN 500MG", "batch": "A101", "expiry": "2027-06-30", "rate": 25.0, "stock": 10},
    ]
if "cart" not in st.session_state: st.session_state.cart = []
if "bill_no" not in st.session_state: st.session_state.bill_no = 1
if "sales" not in st.session_state: st.session_state.sales = []
if "wanted" not in st.session_state: st.session_state.wanted = []
if "daily_cash" not in st.session_state: 
    st.session_state.daily_cash = {"opening": 1000.0, "expenses": 0.0}
if "active_tab" not in st.session_state: st.session_state.active_tab = "POS / New Sale"

# Auto update wanted list
for med in st.session_state.medicines:
    if med["stock"] < 20 and not any(w["name"] == med["name"] for w in st.session_state.wanted):
        st.session_state.wanted.append(med.copy())

# Navigation
st.markdown('<div class="top-nav">', unsafe_allow_html=True)
nav_cols = st.columns(6)
tabs = ["POS / New Sale", "Purchase View", "Stock Inventory", "Wanted List", "Daily Cash", "Expiry Alerts"]

for i, tab_name in enumerate(tabs):
    if nav_cols[i].button(tab_name, type="primary" if st.session_state.active_tab == tab_name else "secondary"):
        st.session_state.active_tab = tab_name
        st.rerun()
st.markdown('</div>', unsafe_allow_html=True)

# 1. POS / NEW SALE
if st.session_state.active_tab == "POS / New Sale":
    col1, col2 = st.columns([1.5, 2.5])

    with col1:
        st.subheader(f"Bill No: {st.session_state.bill_no}")
        with st.form("pos_form"):
            med_names = [m["name"] for m in st.session_state.medicines]
            selected_drug = st.selectbox("Select Drug", med_names)
            
            med = next((m for m in st.session_state.medicines if m["name"] == selected_drug), None)
            qty = st.number_input("Qty", min_value=1, value=1)
            rate = st.number_input("Rate", value=float(med["rate"]) if med else 0.0)
            
            if st.form_submit_button("Add to Bill"):
                if med and med["stock"] >= qty:
                    st.session_state.cart.append({
                        "Drug": med["name"], "Qty": qty, "Rate": rate, "Total": qty * rate
                    })
                    st.rerun()
                else:
                    st.error("Insufficient Stock!")

    with col2:
        st.subheader("Current Bill")
        if st.session_state.cart:
            df = pd.DataFrame(st.session_state.cart)
            st.table(df)
            total = df["Total"].sum()
            st.metric("Grand Total", f"₹{total:.2f}")
            
            if st.button("Complete Bill & Print"):
                for item in st.session_state.cart:
                    for m in st.session_state.medicines:
                        if m["name"] == item["Drug"]:
                            m["stock"] = max(0, m["stock"] - item["Qty"])
                
                st.session_state.sales.append({
                    "Bill No": st.session_state.bill_no,
                    "Date": datetime.now().strftime("%Y-%m-%d"),
                    "Total": total
                })
                st.session_state.bill_no += 1
                st.session_state.cart = []
                st.rerun()

# 2. PURCHASE VIEW (Excel Download & Upload)
elif st.session_state.active_tab == "Purchase View":
    st.subheader("Purchase Entry")
    
    # Excel Template Download
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
        df_template = pd.DataFrame(columns=["Drug", "Batch", "Expiry", "Rate", "Qty"])
        df_template.to_excel(writer, index=False)

    st.download_button(
        label="📥 Download Excel Template",
        data=buffer.getvalue(),
        file_name="purchase_template.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    
    st.divider()
    
    # Excel Upload
    uploaded_file = st.file_uploader("Upload Purchase Excel", type=["xlsx"])
    if uploaded_file:
        df_excel = pd.read_excel(uploaded_file)
        st.table(df_excel)
        if st.button("Add Excel Stock to Inventory"):
            for _, row in df_excel.iterrows():
                found = False
                for m in st.session_state.medicines:
                    if m["name"] == row["Drug"]:
                        m["stock"] += int(row["Qty"])
                        found = True
                        break
                if not found:
                    st.session_state.medicines.append({
                        "name": row["Drug"], "batch": row["Batch"], 
                        "expiry": str(row["Expiry"])[:10], "rate": float(row["Rate"]), "stock": int(row["Qty"])
                    })
            st.success("Stock updated from Excel!")

# 3. STOCK INVENTORY
elif st.session_state.active_tab == "Stock Inventory":
    st.subheader("Stock Inventory")
    st.table(pd.DataFrame(st.session_state.medicines))

# 4. WANTED LIST
elif st.session_state.active_tab == "Wanted List":
    st.subheader("Wanted List (Auto-generated)")
    if st.session_state.wanted:
        st.table(pd.DataFrame(st.session_state.wanted))
    else:
        st.info("All stocks are sufficient.")

# 5. DAILY CASH
elif st.session_state.active_tab == "Daily Cash":
    st.subheader("Daily Cash Register")
    today_str = datetime.now().strftime("%Y-%m-%d")
    today_sales = [s for s in st.session_state.sales if s["Date"] == today_str]
    total_sales_amt = sum(s["Total"] for s in today_sales)
    
    st.metric("Today's Total Sales", f"₹{total_sales_amt:.2f}")
    exp = st.number_input("Today's Expenses", value=st.session_state.daily_cash["expenses"])
    if st.button("Save Daily Expense"):
        st.session_state.daily_cash["expenses"] = exp
        st.success("Expense saved!")
    
    net_cash = st.session_state.daily_cash["opening"] + total_sales_amt - exp
    st.metric("Net Cash in Hand", f"₹{net_cash:.2f}")

# 6. EXPIRY ALERTS
elif st.session_state.active_tab == "Expiry Alerts":
    st.subheader("Expiry Alerts")
    today = datetime.now()
    expired_list = []
    for m in st.session_state.medicines:
        try:
            exp_date = datetime.strptime(str(m["expiry"])[:10], "%Y-%m-%d")
            if exp_date < today:
                expired_list.append(m)
        except ValueError:
            pass
    if expired_list:
        st.table(pd.DataFrame(expired_list))
    else:
        st.success("No expired medicines found.")
