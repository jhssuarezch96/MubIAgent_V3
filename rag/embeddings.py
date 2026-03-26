from langchain_community.embeddings import OllamaEmbeddings
from config import EMBED_MODEL

def get_embeddings():

    embeddings = OllamaEmbeddings(
        model=EMBED_MODEL
    )

    return embeddings