
from backend.vector_store import get_vector_store


def retrieve_documents(query: str, k: int = 6):
    vector_store = get_vector_store()

    relevant_documents = vector_store.max_marginal_relevance_search(
        query=query,
        k=k,
        fetch_k=20,
        lambda_mult=0.7
    )

    return relevant_documents
