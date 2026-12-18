
from uuid import uuid4

from sqlalchemy import select, func, delete

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    Document,
    DocumentChunk
)


def main():

    print("Testing document database...\n")

    with CloudSessionLocal() as db:

        try:

            user_a = User(
                telegram_user_id=-(uuid4().int % 10**15 + 1),
                username="document_test_a",
                is_active=True
            )

            user_b = User(
                telegram_user_id=-(uuid4().int % 10**15 + 1),
                username="document_test_b",
                is_active=True
            )

            db.add_all([user_a, user_b])
            db.flush()

            print("Test user creation: PASSED")

            document = Document(
                user_id=user_a.id,
                filename="sample.pdf",
                file_type="pdf",
                file_size=1024,
                status="ready",
                total_chunks=1
            )

            db.add(document)
            db.flush()

            document_id = document.id

            print("Document creation: PASSED")

            chunk = DocumentChunk(
                document_id=document_id,
                chunk_index=0,
                content=(
                    "Machine learning is a branch "
                    "of artificial intelligence."
                ),
                embedding=[1.0] + [0.0] * 383,
                chunk_metadata={
                    "page": 1,
                    "source": "sample.pdf"
                }
            )

            db.add(chunk)
            db.flush()

            print("Document chunk creation: PASSED")

            user_a_documents = db.execute(
                select(Document).where(
                    Document.user_id == user_a.id
                )
            ).scalars().all()

            user_b_documents = db.execute(
                select(Document).where(
                    Document.user_id == user_b.id
                )
            ).scalars().all()

            assert len(user_a_documents) == 1
            assert len(user_b_documents) == 0

            print("Document ownership filter: PASSED")

            query_vector = [1.0] + [0.0] * 383

            def search_chunks(user_id):

                return db.execute(
                    select(DocumentChunk)
                    .join(
                        Document,
                        DocumentChunk.document_id
                        == Document.id
                    )
                    .where(
                        Document.user_id == user_id,
                        Document.status == "ready"
                    )
                    .order_by(
                        DocumentChunk.embedding
                        .cosine_distance(query_vector)
                    )
                    .limit(5)
                ).scalars().all()

            results_a = search_chunks(user_a.id)
            results_b = search_chunks(user_b.id)

            assert len(results_a) == 1
            assert len(results_b) == 0

            print("User-specific vector search: PASSED")

            db.execute(
                delete(Document).where(
                    Document.id == document_id
                )
            )

            remaining_chunks = db.execute(
                select(func.count())
                .select_from(DocumentChunk)
                .where(
                    DocumentChunk.document_id
                    == document_id
                )
            ).scalar_one()

            assert remaining_chunks == 0

            print("Cascade deletion: PASSED")

            print("\nAll document database tests passed!")

        finally:

            db.rollback()

            print("Test data rolled back.")


if __name__ == "__main__":
    main()
