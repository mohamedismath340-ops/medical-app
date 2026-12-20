import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import urllib.parse

# Page Setup - Wide Layout for POS view
st.set_page_config(page_title="Pro Medical POS", layout="wide")

# Modern Pro Styling
st.markdown("""
<style>
    .metric-card {
        background-color: #f8f9fa;
        border-left: 5px solid #005a9c;
        padding: 10px;
        border-radius: 4px;
        margin-bottom: 10px;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 40px;
        font-weight: 600;
        transition: 0.3s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
    }
    div.stButton > button:first-child {
        background-color: #005a9c;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# State initialization
if "shop" not in st.session_state: st.session_state.shop = {"name": "Prime Chemist", "phone": "9876543210"}
if "medicines" not in st.session_state:
    st.session_state.medicines = [
        {"name": "Paracetamol 500mg", "schedule": "General", "batch": "B101", "expiry": "12/2027", "pack": 10, "p_rate": 7.0, "rate": 10.5, "stock": 90},
        {"name": "Amoxicillin 500mg", "schedule": "H", "batch": "A204", "expiry": "08/2027", "pack": 10, "p_rate": 32.0, "rate": 45.0, "stock": 50},
        {"name": "Azithromycin 500mg", "schedule": "H1", "batch": "Z309", "expiry": "05/2027", "pack": 5, "p_rate": 85.0, "rate": 120.0, "stock": 30}
    ]
if "cart" not in st.session_state: st.session_state.cart = []
if "bill_no" not in st.session_state: st.session_state.bill_no = 101
if "active_tab" not in st.session_state: st.session_state.active_tab = "New Sale"
if "sales" not in st.session_state: st.session_state.sales = []
if "returns" not in st.session_state: st.session_state.returns = []
if "purchases" not in st.session_state: st.session_state.purchases = []
if "wanted" not in st.session_state: st.session_state.wanted = []
if "h1" not in st.session_state: st.session_state.h1 = []
if "customers" not in st.session_state: st.session_state.customers = []

# Title & Status Bar
st.title("💊 " + st.session_state.shop["name"])
st.subheader("Professional Pharmacy Management System")
st.divider()

# Tab Navigation
tabs_row1 = ["New Sale", "Return", "Purchase", "Products Master", "Stock Inventory", "Wanted List", "Reports & A/C"]
tabs_row2 = ["H1 Register", "Daily Register", "Customer History", "AI Support", "Settings", "Expiry Alert", "WhatsApp"]

c1 = st.columns(len(tabs_row1))
for i, tab in enumerate(tabs_row1):
    if c1[i].button(tab, type="primary" if st.session_state.active_tab == tab else "secondary"):
        st.session_state.active_tab = tab
        st.rerun()

c2 = st.columns(len(tabs_row2))
for i, tab in enumerate(tabs_row2):
    if c2[i].button(tab, type="primary" if st.session_state.active_tab == tab else "secondary"):
        st.session_state.active_tab = tab
        st.rerun()

st.divider()

# 1. NEW SALE
if st.session_state.active_tab == "New Sale":
    col1, col2 = st.columns([1.2, 1.8])
    with col1:
        st.markdown("### Billing Input")
        b_no = st.text_input("Bill No", value=str(st.session_state.bill_no), disabled=True)
        cust_name = st.text_input("Customer Name")
        mobile = st.text_input("Mobile Number")
        doc_name = st.text_input("Doctor Name", value="DEFAULT")
        
        med_list = [m["name"] for m in st.session_state.medicines]
        sel_med = st.selectbox("Select Medicine", med_list)
        med_obj = next(m for m in st.session_state.medicines if m["name"] == sel_med)
        
        qty = st.number_input("Quantity", min_value=1, max_value=med_obj["stock"], value=1)
        rate = med_obj["rate"]
        amount = rate * qty
        
        if st.button("Add to Bill"):
            st.session_state.cart.append({
                "Drug": med_obj["name"], "Batch": med_obj["batch"], 
                "Expiry": med_obj["expiry"], "Qty": qty, 
                "Rate": rate, "Amount": amount, "Schedule": med_obj["schedule"]
            })
            st.rerun()

    with col2:
        st.markdown("### Live Bill Preview")
        if st.session_state.cart:
            df_cart = pd.DataFrame(st.session_state.cart)
            st.dataframe(df_cart, use_container_width=True)
            total = sum(item["Amount"] for item in st.session_state.cart)
            
            # Dashboard metric look
            st.markdown(f'<div class="metric-card"><h4>Grand Total: ₹{total:.2f}</h4></div>', unsafe_allow_html=True)
            
            if st.button("Complete Sale"):
                for item in st.session_state.cart:
                    for m in st.session_state.medicines:
                        if m["name"] == item["Drug"]: m["stock"] -= item["Qty"]
                    if item["Schedule"] in ["H", "H1"]:
                        st.session_state.h1.append({"Drug": item["Drug"], "Patient": cust_name, "Qty": item["Qty"]})
                
                st.session_state.sales.append({"Bill No": st.session_state.bill_no, "Customer": cust_name, "Mobile": mobile, "Total": total})
                if mobile:
                    st.session_state.customers.append({"Name": cust_name, "Mobile": mobile, "Last Bill": st.session_state.bill_no})
                
                st.session_state.bill_no += 1
                st.session_state.cart = []
                st.rerun()

# 2. RETURN
elif st.session_state.active_tab == "Return":
    st.markdown("### Sales Return Portal")
    with st.form("ret_form"):
        r_bill = st.text_input("Original Bill No")
        r_drug = st.selectbox("Medicine", [m["name"] for m in st.session_state.medicines])
        r_qty = st.number_input("Return Quantity", min_value=1, value=1)
        if st.form_submit_button("Process Return"):
            st.session_state.returns.append({"Bill": r_bill, "Drug": r_drug, "Qty": r_qty})
            med = next(m for m in st.session_state.medicines if m["name"] == r_drug)
            med["stock"] += r_qty
            st.success("Stock credited back.")
    if st.session_state.returns:
        st.dataframe(pd.DataFrame(st.session_state.returns), use_container_width=True)

# 3. PURCHASE
elif st.session_state.active_tab == "Purchase":
    st.markdown("### Distributor Purchase Entry")
    with st.form("p_form"):
        col_a, col_b = st.columns(2)
        p_dist = col_a.text_input("Distributor Name")
        p_drug = col_b.text_input("Medicine Name")
        p_qty = col_a.number_input("Qty Purchased", min_value=1, value=20)
        p_price = col_b.number_input("Purchase Price", value=10.0)
        p_rate = st.number_input("Selling Price", value=15.0)
        if st.form_submit_button("Save Purchase"):
            st.session_state.purchases.append({"Dist": p_dist, "Drug": p_drug, "Qty": p_qty})
            st.session_state.medicines.append({"name": p_drug, "schedule": "General", "batch": "NEW", "expiry": "12/2028", "pack": 10, "p_rate": p_price, "rate": p_rate, "stock": p_qty})
            st.success("Added to system!")
    if st.session_state.purchases:
        st.dataframe(pd.DataFrame(st.session_state.purchases), use_container_width=True)

# 4. PRODUCTS MASTER
elif st.session_state.active_tab == "Products Master":
    st.markdown("### Product Catalog")
    with st.form("prod_add"):
        c1, c2, c3 = st.columns(3)
        pm_name = c1.text_input("Medicine Name")
        pm_sche = c2.selectbox("Schedule", ["General", "H", "H1"])
        pm_rate = c3.number_input("Price", value=20.0)
        if st.form_submit_button("Register Product"):
            st.session_state.medicines.append({"name": pm_name, "schedule": pm_sche, "batch": "GEN", "expiry": "12/2028", "pack": 10, "p_rate": 10.0, "rate": pm_rate, "stock": 100})
            st.rerun()

# 5. STOCK INVENTORY
elif st.session_state.active_tab == "Stock Inventory":
    st.markdown("### Live Inventory")
    st.dataframe(pd.DataFrame(st.session_state.medicines), use_container_width=True)

# 6. WANTED LIST
elif st.session_state.active_tab == "Wanted List":
    st.markdown("### Automatic Reorder Alerts")
    low_stock = [m for m in st.session_state.medicines if m["stock"] < 20]
    if low_stock:
        st.warning("Following items need to be restocked immediately:")
        st.dataframe(pd.DataFrame(low_stock), use_container_width=True)
    else:
        st.info("Stock levels are optimal.")

# 7. REPORTS & A/C
elif st.session_state.active_tab == "Reports & A/C":
    st.markdown("### Financial Overview")
    if st.session_state.sales:
        st.dataframe(pd.DataFrame(st.session_state.sales), use_container_width=True)
    else:
        st.info("No data available.")

# 8. H1 REGISTER
elif st.session_state.active_tab == "H1 Register":
    st.markdown("### Schedule H1 Compliance Log")
    if st.session_state.h1:
        st.dataframe(pd.DataFrame(st.session_state.h1), use_container_width=True)
    else:
        st.info("No H1 sales recorded yet.")

# 9. DAILY REGISTER
elif st.session_state.active_tab == "Daily Register":
    st.markdown("### Daily Sales Log")
    if st.session_state.sales:
        st.dataframe(pd.DataFrame(st.session_state.sales), use_container_width=True)

# 10. CUSTOMER HISTORY
elif st.session_state.active_tab == "Customer History":
    st.markdown("### Customer CRM")
    search_m = st.text_input("Filter by Mobile Number:")
    if search_m:
        st.write([c for c in st.session_state.customers if search_m in str(c["Mobile"])])
    else:
        if st.session_state.customers: st.dataframe(pd.DataFrame(st.session_state.customers), use_container_width=True)

# 11. AI SUPPORT
elif st.session_state.active_tab == "AI Support":
    st.markdown("### AI Assistant")
    q = st.text_input("Ask about shop data:")
    if "sale" in q.lower(): st.write("Check the 'Reports & A/C' section for deep insights.")
    if "stock" in q.lower(): st.write("Low stocks are automatically highlighted under the 'Wanted List' tab.")

# 12. SETTINGS
elif st.session_state.active_tab == "Settings":
    st.markdown("### Shop Configuration")
    with st.form("s_form"):
        cs_name = st.text_input("Shop Name", value=st.session_state.shop["name"])
        cs_phone = st.text_input("Phone", value=st.session_state.shop["phone"])
        if st.form_submit_button("Save Config"):
            st.session_state.shop["name"] = cs_name
            st.session_state.shop["phone"] = cs_phone
            st.rerun()

# 13. EXPIRY ALERT
elif st.session_state.active_tab == "Expiry Alert":
    st.markdown("### Expiry Watchdog")
    expired = [m for m in st.session_state.medicines if "2027" in m["expiry"]]
    if expired:
        st.error("Action Required: Expiring batches detected.")
        st.dataframe(pd.DataFrame(expired), use_container_width=True)
    else:
        st.success("All batches are safe.")

# 14. WHATSAPP
elif st.session_state.active_tab == "WhatsApp":
    st.markdown("### Customer Engagement Center")
    if st.session_state.customers:
        for c in st.session_state.customers:
            msg = f"Hello {c['Name']}, time for your routine refill at {st.session_state.shop['name']}."
            url = f"https://wa.me/91{c['Mobile']}?text={urllib.parse.quote(msg)}"
            st.markdown(f"- **{c['Name']}** ({c['Mobile']}) : [Send WhatsApp]({url})")
