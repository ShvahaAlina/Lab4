from pathlib import Path

import streamlit as st

from web.controller import make_pdf

st.title("PDF-звіт")
st.write("Сформувати PDF зі списком ігор, їхніми статусами та QR-кодом.")

if st.button("Сформувати PDF"):
    try:
        st.session_state["pdf_path"] = str(make_pdf())
    except (ValueError, OSError) as error:
        st.session_state.pop("pdf_path", None)
        st.error(str(error))

pdf_path = st.session_state.get("pdf_path")
if pdf_path and Path(pdf_path).exists():
    path = Path(pdf_path)
    st.success(f"PDF збережено: {path}")
    st.download_button(
        "Завантажити PDF",
        data=path.read_bytes(),
        file_name=path.name,
        mime="application/pdf",
    )
