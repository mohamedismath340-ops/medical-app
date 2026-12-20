import streamlit as st

# Initialize medicines in session state
if 'medicines' not in st.session_state:
  st.session_state.medicines = {
      "m001": {"name": "Paracetamol", "price": 10.50, "stock": 90},
      "m002": {"name": "Amoxicillin", "price": 45.00, "stock": 50},
      "m003": {"name": "Azithromycin", "price": 120.00, "stock": 30},
  }

st.title("💊 மெடிக்கல் ஷாப் சிஸ்டம்")

# Sidebar navigation
menu = st.sidebar.selectbox(
    "மெனுவைத் தேர்ந்தெடுக்கவும்",
    ["மருந்துகளைப் பார்க்க", "பில் போட", "புதிய மருந்து சேர்க்க"],
)

medicines = st.session_state.medicines

if menu == "மருந்துகளைப் பார்க்க":
  st.subheader("உள்ள மருந்துகளின் பட்டியல்")
  data = []
  for code, info in medicines.items():
    data.append({
        "Code": code,
        "Name": info["name"],
        "Price (₹)": info["price"],
        "Stock": info["stock"],
    })
  st.table(data)

elif menu == "பில் போட":
  st.subheader("பில் போடும் பகுதி")
  code = st.selectbox("மருந்தைத் தேர்ந்தெடுக்கவும்", list(medicines.keys()))

  if code:
    selected_med = medicines[code]
    st.write(
        f"பெயர்: **{selected_med['name']}** | விலை: ₹**{selected_med['price']}**"
        f" | இருப்பு: **{selected_med['stock']}**"
    )

    qty = st.number_input(
        "எண்ணிக்கை (Quantity)",
        min_value=1,
        max_value=selected_med["stock"],
        value=1,
    )

    if st.button("பில் போட"):
      total = selected_med["price"] * qty
      medicines[code]["stock"] -= qty
      st.success(f"பில் தொகை: ₹{total:.2f}")
      st.info(f"மீதமுள்ள ஸ்டாக்: {medicines[code]['stock']}")

elif menu == "புதிய மருந்து சேர்க்க":
  st.subheader("புதிய மருந்து சேர்த்தல்")
  new_code = st.text_input("புதிய மருந்து கோடு (எ.கா. m004)").strip()
  new_name = st.text_input("மருந்து பெயர்").strip()
  new_price = st.number_input("விலை (₹)", min_value=0.0, format="%.2f")
  new_stock = st.number_input("ஸ்டாக் எண்ணிக்கை", min_value=0, step=1)

  if st.button("மருந்தைச் சேர்க்க"):
    if new_code in medicines:
      st.error("இந்த கோடு ஏற்கனவே உள்ளது!")
    elif new_code and new_name:
      medicines[new_code] = {
          "name": new_name,
          "price": new_price,
          "stock": int(new_stock),
      }
      st.success(f"{new_name} வெற்றிகரமாகச் சேர்க்கப்பட்டது!")
    else:
      st.warning("தயவுசெய்து அனைத்து விவரங்களையும் நிரப்பவும்.")
