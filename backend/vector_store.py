
from langchain_chroma import Chroma

from backend.embedding import get_embedding_model


def get_vector_store():

    embedding_model = get_embedding_model()

    vector_store = Chroma(
        collection_name="documind_documents",
        embedding_function=embedding_model,
        persist_directory="./chroma_db"
    )

    return vector_store


def add_documents(chunks):

    vector_store = get_vector_store()

    vector_store.add_documents(chunks)

    return vector_store
