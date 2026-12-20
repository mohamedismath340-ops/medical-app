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
if "purchases" not in st.session_state: st.session_state.purchases = []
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

# 2. PURCHASE VIEW (Comprehensive Purchase Manager)
elif st.session_state.active_tab == "Purchase View":
    st.subheader("Purchase Manager & Inventory Entry")

    p_tab1, p_tab2 = st.tabs(["📋 View & Filter Purchases", "➕ New Purchase Entry"])

    with p_tab1:
        st.markdown("**Search & Filter Invoices**")
        c1, c2, c3 = st.columns(3)
        with c1:
            from_date = st.date_input("From Date")
        with c2:
            to_date = st.date_input("To Date")
        with c3:
            search_inv = st.text_input("Search Invoice No:")

        filtered_purchases = st.session_state.purchases
        if search_inv:
            filtered_purchases = [p for p in filtered_purchases if search_inv.lower() in p["Invoice No"].lower()]
        else:
            filtered_purchases = [
                p for p in filtered_purchases 
                if pd.to_datetime(from_date) <= pd.to_datetime(p["Date"]) <= pd.to_datetime(to_date)
            ]

        if filtered_purchases:
            df_p = pd.DataFrame(filtered_purchases)
            st.dataframe(df_p[["Date", "Invoice No", "Dealer", "Ledger Account", "Total Amount"]], use_container_width=True)

            selected_inv = st.selectbox("Select Invoice to View or Delete:", [p["Invoice No"] for p in filtered_purchases])
            inv_data = next(p for p in filtered_purchases if p["Invoice No"] == selected_inv)

            st.markdown(f"**Details for Invoice: {inv_data['Invoice No']}**")
            st.table(pd.DataFrame(inv_data["Items"]))

            if st.button("🗑️ Delete this Purchase Invoice", type="primary"):
                st.session_state.purchases = [p for p in st.session_state.purchases if p["Invoice No"] != selected_inv]
                st.warning("Invoice deleted.")
                st.rerun()
        else:
            st.info("No purchase invoices found for the selected criteria.")

    with p_tab2:
        st.markdown("**New Purchase Entry (Manual)**")
        with st.form("manual_purchase_form", clear_on_submit=False):
            col_a, col_b, col_c = st.columns(3)
            dealer = col_a.text_input("Wholesale Dealer Name")
            invoice_no = col_b.text_input("Invoice Number")
            ledger = col_c.text_input("Ledger Account / Payment Status")

            st.markdown("---")
            med_name = st.text_input("Medicine Name").upper()
            batch = st.text_input("Batch No").upper()
            expiry = st.text_input("Expiry Date (YYYY-MM-DD)")
            
            c_qty, c_prate, c_srate = st.columns(3)
            qty = c_qty.number_input("Quantity", min_value=1, value=10)
            p_rate = c_prate.number_input("Purchase Rate (₹)", min_value=0.0, format="%.2f")
            s_rate = c_srate.number_input("Sales Rate (₹)", min_value=0.0, format="%.2f")

            line_total = qty * p_rate

            if st.form_submit_button("Save Purchase Entry"):
                if dealer and invoice_no and med_name:
                    found = False
                    for m in st.session_state.medicines:
                        if m["name"] == med_name and m["batch"] == batch:
                            m["stock"] += qty
                            m["rate"] = s_rate
                            found = True
                            break
                    if not found:
                        st.session_state.medicines.append({
                            "name": med_name, "batch": batch, "expiry": expiry,
                            "rate": s_rate, "stock": qty
                        })

                    st.session_state.purchases.append({
                        "Date": datetime.now().strftime("%Y-%m-%d"),
                        "Invoice No": invoice_no,
                        "Dealer": dealer,
                        "Ledger Account": ledger,
                        "Total Amount": line_total,
                        "Items": [{
                            "Drug": med_name, "Batch": batch, "Expiry": expiry,
                            "Qty": qty, "Purchase Rate": p_rate, "Sales Rate": s_rate, "Total": line_total
                        }]
                    })
                    st.success(f"Invoice {invoice_no} saved and stock updated!")
                    st.rerun()
                else:
                    st.error("Please fill in Dealer, Invoice No, and Drug Name.")

        st.markdown("---")
        st.markdown("**Or Import via CSV (Opens directly in Excel)**")
        df_template = pd.DataFrame(columns=["Drug", "Batch", "Expiry", "Rate", "Qty"])
        csv_data = df_template.to_csv(index=False).encode("utf-8")
        st.download_button("📥 Download Bulk CSV Template", data=csv_data, file_name="bulk_purchase.csv", mime="text/csv")

        uploaded_file = st.file_uploader("Upload Bulk CSV", type=["csv"])
        if uploaded_file:
            df_csv = pd.read_csv(uploaded_file)
            st.table(df_csv)
            if st.button("Process Bulk Upload"):
                for _, row in df_csv.iterrows():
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
                st.success("Bulk stock updated!")
                st.rerun()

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
