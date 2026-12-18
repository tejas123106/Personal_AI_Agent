
from sqlalchemy import select

from backend.config import config

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    Document,
    DocumentChunk
)

from backend.services.cloud_embedding_service import (
    generate_embedding
)


def retrieve_cloud_documents(
    telegram_user_id: int,
    question: str,
    top_k: int = 5,
    document_id: int | None = None,
    minimum_similarity: float = 0.25
):

    if not question or not question.strip():

        raise ValueError(
            "Question cannot be empty."
        )

    top_k = max(1, min(top_k, 10))

    if not 0 <= minimum_similarity <= 1:

        raise ValueError(
            "Invalid similarity threshold."
        )

    query_embedding = generate_embedding(
        question
    )

    distance = (
        DocumentChunk.embedding.cosine_distance(
            query_embedding
        )
    )

    with CloudSessionLocal() as db:

        statement = (
            select(
                DocumentChunk,
                Document.filename,
                (1 - distance).label("similarity")
            )
            .join(
                Document,
                DocumentChunk.document_id
                == Document.id
            )
            .join(
                User,
                Document.user_id == User.id
            )
            .where(
                User.telegram_user_id
                == telegram_user_id,

                User.is_active.is_(True),

                Document.status == "ready",

                Document.embedding_model
                == config.CLOUD_EMBEDDING_MODEL
            )
        )

        if document_id is not None:

            statement = statement.where(
                Document.id == document_id
            )

        statement = (
            statement
            .order_by(distance)
            .limit(top_k)
        )

        rows = db.execute(statement).all()

        results = []

        for chunk, filename, similarity in rows:

            similarity = float(similarity)

            if similarity < minimum_similarity:

                continue

            results.append({
                "document_id": chunk.document_id,
                "filename": filename,
                "chunk_index": chunk.chunk_index,
                "content": chunk.content,
                "metadata": chunk.chunk_metadata,
                "similarity": round(similarity, 4)
            })

        return results

