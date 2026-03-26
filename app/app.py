import sys
import os
import re
import pandas as pd



# =============================
# IMPORTS DEL SISTEMA
# =============================

from core.agent import ask_agent_stream
from core.auth import login
from core.feedback import save_feedback
from tools.quotation.service import QuoteEngine
from catalog.product_db import ProductDB
from learning import learn_from_correction
from tools.quotation.pdf import PDFGenerator
from tools.cotizador.config import INCOTERMS


# =============================
# CONFIGURACIÓN DE PÁGINA
# =============================

st.set_page_config(
    page_title="MubIAgent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =============================
# INICIALIZAR OBJETOS
# =============================

service = QuoteEngine()
db = ProductDB()

agent_avatar = "mubia_agent.png"
logo = "logo_mubiagent.png"


# =============================
# SESSION STATE
# =============================

if "admin" not in st.session_state:
    st.session_state.admin = False

if "product_memory" not in st.session_state:
    st.session_state.product_memory = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "last_question" not in st.session_state:
    st.session_state.last_question = None

if "last_answer" not in st.session_state:
    st.session_state.last_answer = None


# =============================
# CSS PERSONALIZADO
# =============================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(90deg,#2b2b2b,#3a3a3a);
}

.logo-title {
    display:flex;
    align-items:center;
    gap:8px;
}

.title {
    font-size:50px;
    font-family:"Arial Rounded MT Bold","Arial Rounded MT", Arial, sans-serif;
    color:white;
}

.green {
    color:#9acd32;
}

.subtitle {
    font-size:15px;
    color:#cfcfcf;
}

.stChatInput textarea {
    background-color:#2f3032 !important;
    color:white !important;
    border-radius:25px !important;
    border:none !important;
    padding:30px !important;
    font-size:18px !important;
    min-height:120px !important;
}

textarea::placeholder {
    color:#bfbfbf !important;
}

button[kind="primary"]{
    background:#9acd32;
    border:none;
    border-radius:15px;
}

[data-testid="stChatMessage"] {
    background:#2f3032;
    color:white;
    border-radius:12px;
    padding:15px;
}

</style>
""", unsafe_allow_html=True)


# =============================
# HEADER + LAYOUT PRINCIPAL
# =============================

col_chat, col_tools = st.columns([1, 2])

# =============================
# HEADER GLOBAL
# =============================

st.markdown(
    """
    <div class="title">
    Mub<span class="green">IA</span>gent
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown(
"""
<div class="subtitle">
Especialista en productos de Mubi Medical
</div>
""",
unsafe_allow_html=True
)

# =============================
# PANEL HERRAMIENTAS (DERECHA)
# =============================

with col_tools:

    st.markdown("## 🧰 Herramientas")

    if "active_tool" not in st.session_state:
        st.session_state.active_tool = None

    # =============================
    # BOTONES PRINCIPALES
    # =============================

    if st.session_state.active_tool is None:

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("💰 Cotizador"):
                st.session_state.active_tool = "cotizador"
                st.rerun()

        with col2:
            if st.button("🔍 Buscador"):
                st.session_state.active_tool = "buscador"
                st.rerun()

        with col3:
            if st.button("📊 Comparador"):
                st.session_state.active_tool = "comparador"
                st.rerun()

    # =============================
    # COTIZADOR
    # =============================

    elif st.session_state.active_tool == "cotizador":

        if st.button("⬅ Volver"):
            st.session_state.active_tool = None
            st.rerun()

        with st.expander("💰 Generar Cotización", expanded=True):

            # --- Selección ---
            country = st.selectbox(
                "País",
                ["Colombia", "USA", "Mexico", "Jordan"]
            )

            incoterm = st.selectbox(
                "Incoterm",
                list(INCOTERMS.keys())
            )

            if incoterm in INCOTERMS:
                st.caption(INCOTERMS[incoterm]["description"])

            client = st.text_input("Cliente")
            company = st.text_input("Empresa")
            discount = st.slider("Descuento %", 0, 50, 10)

            # =============================
            # BUSCADOR PRODUCTOS
            # =============================

            query = st.text_input("Buscar producto")

            if query:
                results = db.search(query)

                for r in results:

                    col1, col2 = st.columns([4,1])

                    with col1:
                        st.write(f"{r['codigo']} — {r['descripcion']}")

                    with col2:
                        if st.button("Añadir", key=r["codigo"]):

                            new_row = pd.DataFrame({
                                "codigo": [r["codigo"]],
                                "cantidad": [1]
                            })

                            st.session_state.products = pd.concat(
                                [st.session_state.products, new_row],
                                ignore_index=True
                            )

                            st.rerun()

            # =============================
            # TABLA
            # =============================

            if "products" not in st.session_state:
                st.session_state.products = pd.DataFrame({
                    "codigo": [""],
                    "cantidad": [1]
                })

            st.session_state.products = st.data_editor(
                st.session_state.products,
                num_rows="dynamic",
                key="products_editor",
                column_config={
                    "codigo": st.column_config.TextColumn("Código"),
                    "cantidad": st.column_config.NumberColumn(
                        "Cantidad",
                        min_value=1,
                        step=1
                    )
                }
            )

            # =============================
            # GENERAR PDF
            # =============================

            if st.button("Generar Cotización"):

                pdf = PDFGenerator()

                items = service.build(
                    st.session_state.products.to_dict("records"),
                    discount,
                    country
                )

                client_data = {
                    "name": client,
                    "company": company,
                }

                normalized_items = []
                for item in items:
                    normalized_item = {k.strip().lower(): v for k, v in item.items()}
                    if "descripcion" not in normalized_item:
                        normalized_item["descripcion"] = "Sin descripción"
                    normalized_items.append(normalized_item)

                pdf_file = pdf.generate(
                    client_data,
                    normalized_items,
                    country,
                    incoterm
                )

                with open(pdf_file, "rb") as f:
                    st.download_button(
                        label="Descargar Cotización",
                        data=f,
                        file_name="cotizacion.pdf",
                        mime="application/pdf"
                    )

    # =============================
    # HISTORIAL CHAT
    # =============================

    for msg in st.session_state.messages:

        if msg["role"] == "user":
            with st.chat_message("user"):
                st.write(msg["content"])

        else:
            with st.chat_message("assistant", avatar=agent_avatar):
                st.write(msg["content"])

    # =============================
    # INPUT CHAT
    # =============================

    question = st.chat_input("Escribe tu pregunta sobre productos Mubi Medical...")

    if question:

        pattern = r"\b\d{2}[A-Z]{2}\d{2}\b"
        match = re.search(pattern, question.upper())

        if match:
            st.session_state.product_memory = match.group(0)

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.write(question)

        # DETECTAR SI ES COTIZACIÓN
        if "cotizar" in question.lower():

            result = service.generate(question)

            if "error" in result:
                response = result["error"]

            else:
                items = result["items"]
                pdf_file = result["pdf"]

                item = items[0]

                response = f"""
                Producto: {item['modelo']}
                Cantidad: {item['cantidad']}
                Precio descuento: {item['precio_descuento']}
                Total: {item['total']}
                """

                st.download_button(
                    "Descargar cotización PDF",
                    open(pdf_file, "rb"),
                    file_name=pdf_file
                )

        else:

            with st.spinner("MubIAgent está pensando..."):

                response = st.write_stream(
                    ask_agent_stream(
                        question,
                        st.session_state.product_memory
                    )
                )

        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

        with st.chat_message("assistant", avatar=agent_avatar):
            st.write(response)



