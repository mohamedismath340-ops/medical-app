importdatetime
from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Medical POS", layout="wide")

# ----------------- INITIAL STATE -----------------
if "shop" not in st.session_state:
  st.session_state.shop = {
      "name": "My Medical Shop",
      "phone": "9876543210",
  }

# Sample inventory - Fresh start
if "medicines" not in st.session_state:
  st.session_state.medicines = [
      {
          "name": "Paracetamol 500mg",
          "batch": "P101",
          "rate": 10.0,
          "stock": 100,
      },
      {
          "name": "Amoxicillin 500mg",
          "batch": "A202",
          "rate": 25.0,
          "stock": 50,
      },
      {
          "name": "Azithromycin 500mg",
          "batch": "Z303",
          "rate": 120.0,
          "stock": 20,
      },
  ]

if "cart" not in st.session_state:
  st.session_state.cart = []
if "bill_no" not in st.session_state:
  st.session_state.bill_no = 1
if "sales" not in st.session_state:
  st.session_state.sales = []
if "page" not in st.session_state:
  st.session_state.page = "POS"

# ----------------- SIDEBAR NAVIGATION -----------------
st.sidebar.title("Navigation")
if st.sidebar.button("POS / Billing"):
  st.session_state.page = "POS"
if st.sidebar.button("Inventory"):
  st.session_state.page = "Inventory"
if st.sidebar.button("Sales History"):
  st.session_state.page = "History"

# ----------------- PAGE 1: POS / BILLING -----------------
if st.session_state.page == "POS":
  st.title("Medical Store Billing")

  # Billing Details
  c1, c2, c3 = st.columns(3)
  bill_no = c1.number_input(
      "Bill No:", value=st.session_state.bill_no, disabled=True
  )
  bill_date = c2.text_input(
      "Date:", value=datetime.now().strftime("%Y-%m-%d"), disabled=True
  )
  cust_name = c3.text_input("Customer Name:", value="Walk-in")

  left, right = st.columns([1.2, 2.5])

  with left:
    with st.form("add_item", clear_on_submit=True):
      st.subheader("Add Medicine")

      med_names = [m["name"] for m in st.session_state.medicines]
      selected_med = st.selectbox("Select Medicine:", med_names)

      # Get current medicine details
      med = next(
          m for m in st.session_state.medicines if m["name"] == selected_med
      )

      qty = st.number_input("Quantity:", min_value=1, value=1)
      rate = st.number_input(
          "Rate (₹):", value=float(med["rate"]), disabled=False
      )

      # Auto calc line total
      line_total = qty * rate
      st.write(f"**Total Amount: ₹** {line_total:.2f}")

      add_btn = st.form_submit_button("Add to Cart")
      if add_btn:
        if med["stock"] < qty:
          st.error("Insufficient Stock!")
        else:
          st.session_state.cart.append({
              "S.No": len(st.session_state.cart) + 1,
              "Medicine": med["name"],
              "Batch": med["batch"],
              "Qty": qty,
              "Rate": rate,
              "Total": line_total,
          })
          st.rerun()

  with right:
    st.subheader("Current Bill Items")
    if st.session_state.cart:
      df_cart = pd.DataFrame(st.session_state.cart)
      st.table(df_cart[["S.No", "Medicine", "Batch", "Qty", "Rate", "Total"]])

      subtotal = sum(item["Total"] for item in st.session_state.cart)
      st.metric(label="Grand Total", value=f"₹{subtotal:.2f}")

      pay_mode = st.radio("Payment Mode:", ["Cash", "UPI", "Credit"], horizontal=True)

      if st.button("Complete Bill & Print"):
        # Deduct stock
        for item in st.session_state.cart:
          for m in st.session_state.medicines:
            if m["name"] == item["Medicine"]:
              m["stock"] -= item["Qty"]

        # Save sale
        st.session_state.sales.append({
            "Bill No": bill_no,
            "Date": bill_date,
            "Customer": cust_name,
            "Items Count": len(st.session_state.cart),
            "Payment": pay_mode,
            "Total": subtotal,
        })

        # Reset for next bill
        st.session_state.cart = []
        st.session_state.bill_no += 1
        st.success(f"Bill #{bill_no} completed!")
        st.rerun()

      if st.button("Clear Cart"):
        st.session_state.cart = []
        st.rerun()

    else:
      st.write("Cart is empty.")

# ----------------- PAGE 2: INVENTORY -----------------
elif st.session_state.page == "Inventory":
  st.title("Stock Inventory")
  df_med = pd.DataFrame(st.session_state.medicines)
  st.table(df_med)

# ----------------- PAGE 3: HISTORY -----------------
elif st.session_state.page == "History":
  st.title("Sales History")
  if st.session_state.sales:
    df_sales = pd.DataFrame(st.session_state.sales)
    st.table(df_sales)
  else:
    st.write("No sales yet.")
