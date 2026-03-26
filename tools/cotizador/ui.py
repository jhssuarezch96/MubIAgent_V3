import streamlit as st
from tools.cotizador.service import CotizadorService
from tools.cotizador.pdf import PDFGenerator

service = CotizadorService()

def render():

    st.title("💰 Cotizador")

    # -------------------------
    # DATOS
    # -------------------------

    country = st.selectbox(
        "País",
        ["Colombia", "USA", "Mexico", "Jordan"]
    )

    incoterm = st.selectbox(
        "Incoterm",
        ["EXW", "FOB", "DAP", "DDP"]
    )

    client = st.text_input("Cliente")
    discount = st.slider("Descuento", 0, 50, 10)

    # -------------------------
    # TABLA PRODUCTOS
    # -------------------------

    if "products_table" not in st.session_state:
        st.session_state.products_table = [{"codigo": "", "cantidad": 1}]

    st.session_state.products_table = st.data_editor(
        st.session_state.products_table,
        num_rows="dynamic"
    )

    # -------------------------
    # GENERAR
    # -------------------------

    if st.button("Generar Cotización"):

        items = service.build_items(
            st.session_state.products_table,
            discount,
            country
        )

        pdf = PDFGenerator()

        client_data = {
            "name": client,
            "company": ""
        }

        pdf_file = pdf.generate(
            client_data,
            items,
            country,
            incoterm
        )

        with open(pdf_file, "rb") as f:
            st.download_button(
                "Descargar PDF",
                f,
                file_name="cotizacion.pdf"
            )