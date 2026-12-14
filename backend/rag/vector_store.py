
import hashlib
from pathlib import Path

from langchain_chroma import Chroma

from backend.config import config
from backend.rag.embeddings import embeddings


def get_vector_store(thread_id: str):

    Path(config.CHROMA_DB_PATH).mkdir(
        parents=True,
        exist_ok=True
    )

    collection_id = hashlib.sha256(
        thread_id.encode("utf-8")
    ).hexdigest()[:32]

    collection_name = f"docs_{collection_id}"

    vector_store = Chroma(
        collection_name=collection_name,
        embedding_function=embeddings,
        persist_directory=config.CHROMA_DB_PATH
    )

    return vector_store


def store_documents(chunks, thread_id: str):

    vector_store = get_vector_store(thread_id)

    vector_store.add_documents(chunks)

    return len(chunks)
