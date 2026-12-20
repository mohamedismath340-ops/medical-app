import io

# Purchase View பகுதிக்குள்:
buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
    df_template = pd.DataFrame(columns=["Drug", "Batch", "Expiry", "Rate", "Qty"])
    df_template.to_excel(writer, index=False)

st.download_button(
    label="Download Excel Template",
    data=buffer.getvalue(),
    file_name="purchase_template.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
