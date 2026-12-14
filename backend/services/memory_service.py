
import hashlib

from pathlib import Path

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_core.documents import Document

from backend.config import config

from backend.database.long_term_memory import (
    save_memory,
    get_memories,
    delete_memory,
    clear_memories,
    count_memories
)


BASE_DIR = Path(__file__).resolve().parents[2]

MEMORY_PATH = BASE_DIR / "data" / "memory_vectors"

MEMORY_PATH.mkdir(
    parents=True,
    exist_ok=True
)


embeddings = OllamaEmbeddings(
    model=config.EMBEDDING_MODEL,
    base_url=config.OLLAMA_BASE_URL
)


def get_memory_store(thread_id: str):

    collection_id = hashlib.sha256(
        thread_id.encode()
    ).hexdigest()[:32]

    return Chroma(
        collection_name=f"memory_{collection_id}",
        embedding_function=embeddings,
        persist_directory=str(MEMORY_PATH)
    )


def remember_information(
    thread_id: str,
    content: str,
    category: str = "general"
):

    saved = save_memory(
        thread_id=thread_id,
        content=content,
        category=category
    )

    return saved


def synchronize_memory_store(thread_id: str):

    memories = get_memories(
        thread_id,
        limit=100
    )

    store = get_memory_store(thread_id)

    existing_ids = store.get()["ids"]

    valid_ids = {
        str(memory["id"])
        for memory in memories
    }

    stale_ids = [
        memory_id
        for memory_id in existing_ids
        if memory_id not in valid_ids
    ]

    if stale_ids:
        store.delete(ids=stale_ids)

    existing_ids = set(existing_ids)

    documents = []
    document_ids = []

    for memory in memories:

        memory_id = str(memory["id"])

        if memory_id in existing_ids:
            continue

        documents.append(
            Document(
                page_content=memory["content"],
                metadata={
                    "memory_id": memory["id"],
                    "category": memory["category"]
                }
            )
        )

        document_ids.append(memory_id)

    if documents:

        store.add_documents(
            documents=documents,
            ids=document_ids
        )

    return store


def retrieve_relevant_memories(
    thread_id: str,
    query: str,
    k: int = 5
):

    if not query.strip():
        return []

    total = count_memories(thread_id)

    if total == 0:
        return []

    store = synchronize_memory_store(
        thread_id
    )

    results = store.similarity_search(
        query,
        k=min(max(k, 1), total, 100)
    )

    return [
        {
            "id": document.metadata["memory_id"],
            "category": document.metadata["category"],
            "content": document.page_content
        }
        for document in results
    ]


def list_saved_memories(thread_id: str):

    return get_memories(
        thread_id,
        limit=100
    )


def forget_information(
    thread_id: str,
    memory_id: int
):

    deleted = delete_memory(
        thread_id,
        memory_id
    )

    if deleted:

        store = get_memory_store(thread_id)

        store.delete(
            ids=[str(memory_id)]
        )

    return deleted


def forget_all_information(thread_id: str):

    deleted_count = clear_memories(
        thread_id
    )

    store = get_memory_store(thread_id)

    existing_ids = store.get()["ids"]

    if existing_ids:

        store.delete(
            ids=existing_ids
        )

    return deleted_count
