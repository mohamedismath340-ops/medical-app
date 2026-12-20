st.markdown('<div class="form-header">Item Scan</div>', unsafe_allow_html=True)

with st.form(key="pos_item_form"):
    med_names = [m["name"] for m in st.session_state.medicines]
    sel_drug = st.selectbox("Drug:", med_names)
    med = next((m for m in st.session_state.medicines if m["name"] == sel_drug), None)

    s1, s2 = st.columns(2)
    schedule = s1.selectbox("Schedule H:", ["General", "H", "H1"])
    rack = s2.text_input("Rack:", value=med["rack"] if med else "0")

    s3, s4 = st.columns(2)
    batch = s3.text_input("Batch:", value=med["batch"] if med else "")
    expiry = s4.text_input("Expiry:", value=med["expiry"] if med else "")

    s5, s6 = st.columns(2)
    qty = s5.number_input("Qty:", min_value=1, value=1)
    rate = s6.number_input("Rate:", value=float(med["rate"]) if med else 0.0, format="%.2f")

    s7, s8 = st.columns(2)
    dis_pct = s7.number_input("Dis %:", value=0.0, format="%.2f")
    line_total = (qty * rate) - ((qty * rate) * (dis_pct / 100))
    s8.text_input("Total:", value=f"{line_total:.2f}", disabled=True)

    s9, s10, s11 = st.columns(3)
    s9.text_input("SGST:", value="2.5", disabled=True)
    s10.text_input("CGST:", value="2.5", disabled=True)
    s11.text_input("Stock:", value=str(med["stock"]) if med else "0", disabled=True)

    submit_pos = st.form_submit_button("➕ Add Item to Bill", type="primary")

if submit_pos:
    if med and med["stock"] >= qty:
        st.session_state.cart.append({
            "S.No": len(st.session_state.cart) + 1,
            "Drug Name": med["name"],
            "Batch": batch,
            "Expiry": expiry,
            "Qty": qty,
            "Sales Rate": rate,
            "Amount": line_total,
        })
        st.rerun()
    else:
        st.error("Insufficient stock!")
