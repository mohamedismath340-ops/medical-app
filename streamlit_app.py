elif st.session_state.active_tab == "Wanted List":
  st.markdown(
      "**Split-Screen Wanted List (Select Low Stock on Left → Add to Cart on"
      " Right)**"
  )

  if "wanted_cart" not in st.session_state:
    st.session_state.wanted_cart = []

  # Top Entry Row
  top_c1, top_c2, top_c3, top_c4, top_c5, top_c6 = st.columns(
      [1.2, 2, 1.5, 0.8, 0.8, 1]
  )
  w_date = top_c1.text_input(
      "Order Date:", value=datetime.now().strftime("%d-%b-%Y")
  )
  w_drug = top_c2.text_input("Drug Name:")
  w_supplier = top_c3.text_input("Supplier Name:", value="ALL")
  w_prate = top_c4.number_input("P.Rate:", value=0.0, format="%.2f")
  w_qty = top_c5.number_input("Required Qty:", min_value=1, value=20)
  top_c6.write("")
  if top_c6.button("+ Add to Cart", type="primary"):
    if w_drug.strip():
      st.session_state.wanted_cart.append({
          "S.No": len(st.session_state.wanted_cart) + 1,
          "Date": w_date,
          "Drug Name": w_drug.strip(),
          "Supplier Name": w_supplier.strip() or "ALL",
          "Stock": 0,
          "Req Qty": int(w_qty),
      })
      st.rerun()

  # Split Screen: Left (Low Stock) & Right (Wanted Cart)
  left_w, right_w = st.columns([1.2, 2.8])

  with left_w:
    st.markdown("**Low Stock Suggestions (Double Click to Fill & Add)**")
    low_items = [m for m in st.session_state.medicines if m["stock"] < 20]
    if low_items:
      df_low = pd.DataFrame([
          {"Drug Name": m["name"], "Stock": m["stock"], "Min": 20}
          for m in low_items
      ])
      st.dataframe(
          df_low, use_container_width=True, hide_index=True, height=280
      )
      if st.button("Add All Low Stock →"):
        existing_names = {
            c["Drug Name"].lower() for c in st.session_state.wanted_cart
        }
        for m in low_items:
          if m["name"].lower() not in existing_names:
            st.session_state.wanted_cart.append({
                "S.No": len(st.session_state.wanted_cart) + 1,
                "Date": w_date,
                "Drug Name": m["name"],
                "Supplier Name": "ALL",
                "Stock": m["stock"],
                "Req Qty": 20,
            })
        st.rerun()
    else:
      st.success("All stock OK!")

  with right_w:
    st.markdown("**Wanted Items Cart (Ready to Order)**")
    cart_cols = ["S.No", "Date", "Drug Name", "Supplier Name", "Stock", "Req Qty"]
    if st.session_state.wanted_cart:
      df_wcart = pd.DataFrame(st.session_state.wanted_cart)[cart_cols]
    else:
      df_wcart = pd.DataFrame(columns=cart_cols)
    st.dataframe(
        df_wcart, use_container_width=True, hide_index=True, height=280
    )

  # Bottom Action Buttons
  b1, b2, b3, b4 = st.columns([1, 1, 1, 1.5])
  if b1.button("Remove Selected"):
    if st.session_state.wanted_cart:
      st.session_state.wanted_cart.pop()
      st.rerun()
  if b2.button("Clear Entire Cart"):
    st.session_state.wanted_cart = []
    st.rerun()
  if b3.button("Save Order"):
    st.success(f"{len(st.session_state.wanted_cart)} items saved!")
  if st.session_state.wanted_cart:
    order_lines = "\n".join([
        f"{i+1}. {x['Drug Name']} - Qty: {x['Req Qty']} ({x['Supplier Name']})"
        for i, x in enumerate(st.session_state.wanted_cart)
    ])
    wa_text = urllib.parse.quote(f"Wanted Order ({w_date}):\n{order_lines}")
    b4.markdown(
        f"[📲 Print & Select WhatsApp](https://wa.me/?text={wa_text})"
    )
