
from backend.rag.vector_store import get_vector_store


def retrieve_documents(
    question: str,
    thread_id: str,
    k: int = 4
):

    vector_store = get_vector_store(thread_id)

    results = vector_store.similarity_search(
        query=question,
        k=k
    )

    return results
