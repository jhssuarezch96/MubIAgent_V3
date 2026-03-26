import os
import pandas as pd
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from config import DATA_PATH
from docling.document_converter import DocumentConverter


def load_all_documents():

    documents_by_product = {}

    for product_folder in os.listdir(DATA_PATH):

        product_path = os.path.join(DATA_PATH, product_folder)

        if not os.path.isdir(product_path):
            continue

        product_code = product_folder.upper()

        if product_code not in documents_by_product:
            documents_by_product[product_code] = []

        # 🔹 AQUÍ FALTABA ESTE LOOP
        for file in os.listdir(product_path):

            file_path = os.path.join(product_path, file)

            # ---------------- PDF ----------------
            if file.lower().endswith(".pdf"):

                loader = PyPDFLoader(file_path)
                pdf_docs = loader.load()

                for doc in pdf_docs:

                    texto_pdf = (
                        f"Información del producto {product_folder}. "
                        f"{doc.page_content}"
                    )

                    documents_by_product[product_code].append(
                        Document(
                            page_content=texto_pdf,
                            metadata={
                                "producto": product_code,
                                "source": file,
                                "tipo_documento": "pdf",
                                "pagina": doc.metadata.get("page", None)
                            }
                        )
                    )

            # ---------------- EXCEL ----------------
            elif file.lower().endswith(".xlsx"):

                try:
                    df = pd.read_excel(file_path)
                except:
                    continue

                for _, row in df.iterrows():

                    nivel = row.get("Nivel")
                    padre = row.get("Padre")
                    codigo = row.get("MP")
                    descripcion = row.get("Descripción")
                    proceso = row.get("Proceso")
                    consumo = row.get("Consumo")
                    consumo_total = row.get("Consumo Total")

                    if pd.notna(descripcion):

                        texto = f"En el producto {product_folder}, "

                        if pd.isna(padre):
                            tipo = "pieza comprada externamente"
                        else:
                            tipo = "pieza fabricada internamente"

                        if pd.notna(codigo):
                            texto += f"la pieza con código {codigo} "

                        texto += f"corresponde a {descripcion}. "
                        texto += f"Es una {tipo}. "

                        if pd.notna(nivel):
                            texto += f"Está en el nivel {nivel} de la estructura. "

                        if pd.notna(proceso):
                            texto += f"Su proceso es {proceso}. "

                        if pd.notna(consumo):
                            texto += f"Tiene un consumo unitario de {consumo}. "

                        if pd.notna(consumo_total):
                            texto += f"El consumo total requerido es {consumo_total}. "

                        documents_by_product[product_code].append(
                            Document(
                                page_content=texto,
                                metadata={
                                    "producto": product_code,
                                    "source": file,
                                    "tipo_documento": "excel",
                                    "tipo_pieza": tipo
                                }
                            )
                        )

    return documents_by_product