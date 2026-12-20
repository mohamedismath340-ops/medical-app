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
