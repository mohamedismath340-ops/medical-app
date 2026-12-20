import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import urllib.parse

# Page Config
st.set_page_config(page_title="Medical Shop POS System", layout="wide")

# CSS
st.markdown("""
<style>
    .block-container { padding-top: 1rem; padding-bottom: 1rem; }
    .stButton > button { width: 100%; padding: 0.3rem; font-size: 0.85rem; border-radius: 4px; }
    .top-bar { background-color: #1a365d; color: white; padding: 10px; border-radius: 5px; font-size: 0.9rem; margin-bottom: 10px; }
</style>
""", unsafe_allow_html=True)

# State initialization
if "shop" not in st.session_state:
    st.session_state.shop = {"name": "My Medical Shop", "phone": "9876543210", "gst": "33XXXXX0000X1Z5"}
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

# Status Bar
st.markdown(f'<div class="top-bar"><b>{st.session_state.shop["name"]}</b> | பில்ஸ்: {len(st.session_state.sales)} | மொத்த விற்பனை: ₹{sum(s["Total"] for s in st.session_state.sales):.2f}</div>', unsafe_allow_html=True)

# Navigation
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
    col1, col2 = st.columns([1, 1.5])
    with col1:
        st.subheader("பில் தயாரிப்பு")
        b_no = st.text_input("பில் எண்", value=str(st.session_state.bill_no), disabled=True)
        cust_name = st.text_input("வாடிக்கையாளர் பெயர்")
        mobile = st.text_input("மொபைல் எண்")
        doc_name = st.text_input("டாக்டர் பெயர்", value="DEFAULT")
        
        med_list = [m["name"] for m in st.session_state.medicines]
        sel_med = st.selectbox("மருந்து", med_list)
        med_obj = next(m for m in st.session_state.medicines if m["name"] == sel_med)
        
        qty = st.number_input("எண்ணிக்கை", min_value=1, max_value=med_obj["stock"], value=1)
        rate = med_obj["rate"]
        amount = rate * qty
        
        if st.button("பட்டியலில் சேர்க்க"):
            st.session_state.cart.append({
                "Drug": med_obj["name"], "Batch": med_obj["batch"], 
                "Expiry": med_obj["expiry"], "Qty": qty, 
                "Rate": rate, "Amount": amount, "Schedule": med_obj["schedule"]
            })
            st.rerun()

    with col2:
        st.subheader("பில் விவரங்கள்")
        if st.session_state.cart:
            df_cart = pd.DataFrame(st.session_state.cart)
            st.dataframe(df_cart, use_container_width=True)
            total = sum(item["Amount"] for item in st.session_state.cart)
            st.write(f"### மொத்த தொகை: ₹{total:.2f}")
            
            if st.button("பில்லை முடிக்க (Complete Sale)"):
                for item in st.session_state.cart:
                    for m in st.session_state.medicines:
                        if m["name"] == item["Drug"]:
                            m["stock"] -= item["Qty"]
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
    st.subheader("சரக்கு திரும்பப் பெறுதல் (Return)")
    with st.form("ret_form"):
        r_bill = st.text_input("பில் எண்")
        r_drug = st.selectbox("மருந்து", [m["name"] for m in st.session_state.medicines])
        r_qty = st.number_input("எண்ணிக்கை", min_value=1, value=1)
        if st.form_submit_button("பழையதை சரிபார்"):
            st.session_state.returns.append({"Bill": r_bill, "Drug": r_drug, "Qty": r_qty})
            med = next(m for m in st.session_state.medicines if m["name"] == r_drug)
            med["stock"] += r_qty
            st.success("திரும்பப் பெறப்பட்டது!")
    if st.session_state.returns:
        st.dataframe(pd.DataFrame(st.session_state.returns), use_container_width=True)

# 3. PURCHASE
elif st.session_state.active_tab == "Purchase":
    st.subheader("புதிய பர்சேஸ் பதிவு (Purchase)")
    with st.form("p_form"):
        p_dist = st.text_input("மொத்த விற்பனையாளர்")
        p_drug = st.text_input("மருந்து பெயர்")
        p_qty = st.number_input("எண்ணிக்கை", min_value=1, value=20)
        p_price = st.number_input("வாங்கிய விலை", value=10.0)
        p_rate = st.number_input("விற்பனை விலை", value=15.0)
        if st.form_submit_button("சேமிக்க"):
            st.session_state.purchases.append({"Dist": p_dist, "Drug": p_drug, "Qty": p_qty})
            st.session_state.medicines.append({"name": p_drug, "schedule": "General", "batch": "NEW", "expiry": "12/2028", "pack": 10, "p_rate": p_price, "rate": p_rate, "stock": p_qty})
            st.success("பர்சேஸ் பதிவானது!")
    if st.session_state.purchases:
        st.dataframe(pd.DataFrame(st.session_state.purchases), use_container_width=True)

# 4. PRODUCTS MASTER
elif st.session_state.active_tab == "Products Master":
    st.subheader("தயாரிப்புகள் மாஸ்டர்")
    with st.form("prod_add"):
        pm_name = st.text_input("மருந்து பெயர்")
        pm_sche = st.selectbox("வகை", ["General", "H", "H1"])
        pm_rate = st.number_input("விலை", value=20.0)
        if st.form_submit_button("சேர்"):
            st.session_state.medicines.append({"name": pm_name, "schedule": pm_sche, "batch": "GEN", "expiry": "12/2028", "pack": 10, "p_rate": 10.0, "rate": pm_rate, "stock": 100})
            st.rerun()

# 5. STOCK INVENTORY
elif st.session_state.active_tab == "Stock Inventory":
    st.subheader("தற்போதைய கையிருப்பு (Stock Inventory)")
    st.dataframe(pd.DataFrame(st.session_state.medicines), use_container_width=True)

# 6. WANTED LIST
elif st.session_state.active_tab == "Wanted List":
    st.subheader("வாண்டட் லிஸ்ட்")
    if len(st.session_state.sales) < 5:
         for m in st.session_state.medicines:
             if m["stock"] < 20: st.warning(f"{m['name']} ஸ்டாக் குறைவாக உள்ளது!")

# 7. REPORTS & A/C
elif st.session_state.active_tab == "Reports & A/C":
    st.subheader("கணக்கு அறிக்கை (Reports & A/C)")
    st.write(f"மொத்த பில் எண்ணிக்கை: {len(st.session_state.sales)}")
    st.dataframe(pd.DataFrame(st.session_state.sales), use_container_width=True)

# 8. H1 REGISTER
elif st.session_state.active_tab == "H1 Register":
    st.subheader("Schedule H1 பில் ரிஜிஸ்டர்")
    if st.session_state.h1:
        st.dataframe(pd.DataFrame(st.session_state.h1), use_container_width=True)
    else:
        st.info("H1 மருந்துகள் ஏதும் விற்கப்படவில்லை.")

# 9. DAILY REGISTER
elif st.session_state.active_tab == "Daily Register":
    st.subheader("தினசரி விற்பனைப் பதிவு")
    st.dataframe(pd.DataFrame(st.session_state.sales), use_container_width=True)

# 10. CUSTOMER HISTORY
elif st.session_state.active_tab == "Customer History":
    st.subheader("வாடிக்கையாளர் வரலாறு")
    search_m = st.text_input("மொபைல் எண்ணை தேடவும்:")
    if search_m:
        st.write([c for c in st.session_state.customers if search_m in str(c["Mobile"])])
    else:
        if st.session_state.customers: st.dataframe(pd.DataFrame(st.session_state.customers), use_container_width=True)

# 11. AI SUPPORT
elif st.session_state.active_tab == "AI Support":
    st.subheader("AI சப்போர்ட் உதவி")
    q = st.text_input("கேள்வி (எ.கா: total sales, low stock):")
    if "sale" in q.lower(): st.write("டீடைல்ஸ் ரிப்போர்ட்ஸ் பகுதியில் உள்ளது.")
    if "stock" in q.lower(): st.write("குறைவாக உள்ள ஸ்டாக் பட்டியல் காண்பிக்கப்படுகிறது.")

# 12. SETTINGS
elif st.session_state.active_tab == "Settings":
    st.subheader("கடை விவரங்கள் (Settings)")
    with st.form("s_form"):
        cs_name = st.text_input("கடை பெயர்", value=st.session_state.shop["name"])
        cs_phone = st.text_input("போன்", value=st.session_state.shop["phone"])
        if st.form_submit_button("மாற்றங்களை சேமி"):
            st.session_state.shop["name"] = cs_name
            st.session_state.shop["phone"] = cs_phone
            st.rerun()

# 13. EXPIRY ALERT
elif st.session_state.active_tab == "Expiry Alert":
    st.subheader("எக்ஸ்பயரி எச்சரிக்கை")
    for m in st.session_state.medicines:
        if "2027" in m["expiry"]: st.error(f"காலாவதி ஆகப்போகும் மருந்து: {m['name']}")

# 14. WHATSAPP
elif st.session_state.active_tab == "WhatsApp":
    st.subheader("மாதந்திர வாடிக்கையாளர் வாட்ஸ்அப்")
    for c in st.session_state.customers:
        msg = f"வணக்கம் {c['Name']}, உங்கள் மருந்து தீர்ந்திருக்கும், தேவைப்பட்டால் அழைக்கவும்."
        url = f"https://wa.me/91{c['Mobile']}?text={urllib.parse.quote(msg)}"
        st.markdown(f"- **{c['Name']}** ({c['Mobile']}) : [வாட்ஸ்அப் அனுப்பு]({url})")
