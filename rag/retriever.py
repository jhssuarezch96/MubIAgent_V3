import os
from langchain_chroma import Chroma


def create_vectorstore(chunks, embeddings, product_code):

    persist_directory = f"vector_db/{product_code}"

    db = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_directory
    )

    return db