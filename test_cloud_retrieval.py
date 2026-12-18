
from secrets import randbelow

from sqlalchemy import select, delete

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    Document
)

from backend.services.cloud_document_service import (
    process_cloud_document
)

from backend.services.cloud_retrieval_service import (
    retrieve_cloud_documents
)

from backend.services.cloud_storage_service import (
    delete_document
)


def main():

    print("Testing cloud document retrieval...\n")

    user_a = -(10**15 + randbelow(10**14))
    user_b = user_a - 1

    try:

        with CloudSessionLocal.begin() as db:

            db.add_all([
                User(
                    telegram_user_id=user_a,
                    username="rag_test_a",
                    is_active=True
                ),
                User(
                    telegram_user_id=user_b,
                    username="rag_test_b",
                    is_active=True
                )
            ])

        print("Test user creation: PASSED")

        content = (
            "Artificial intelligence is a field "
            "of computer science.\n\n"

            "Machine learning is a subset of "
            "artificial intelligence that allows "
            "computers to learn from data.\n\n"

            "Deep learning uses neural networks "
            "with multiple layers."
        ).encode("utf-8")

        result = process_cloud_document(
            telegram_user_id=user_a,
            filename="ai_notes.txt",
            content=content
        )

        assert result["status"] == "ready"

        document_id = result["document_id"]

        print("Cloud document processing: PASSED")

        print(
            "Generated chunks:",
            result["total_chunks"]
        )

        question = "What is machine learning?"

        results = retrieve_cloud_documents(
            telegram_user_id=user_a,
            question=question
        )

        assert results, (
            "No relevant chunks retrieved."
        )

        assert "machine learning" in (
            results[0]["content"].lower()
        )

        print("Vector retrieval: PASSED")

        print(
            "Similarity:",
            results[0]["similarity"]
        )

        print(
            "Retrieved text:",
            results[0]["content"]
        )

        other_results = retrieve_cloud_documents(
            telegram_user_id=user_b,
            question=question
        )

        assert not other_results

        print("Cross-user retrieval blocked: PASSED")

        other_document = retrieve_cloud_documents(
            telegram_user_id=user_b,
            question=question,
            document_id=document_id
        )

        assert not other_document

        print("Cross-user document ID blocked: PASSED")

        print("\nAll cloud retrieval tests passed!")

    finally:

        with CloudSessionLocal() as db:

            rows = db.execute(
                select(
                    Document.user_id,
                    Document.storage_path
                )
                .join(
                    User,
                    Document.user_id == User.id
                )
                .where(
                    User.telegram_user_id.in_(
                        [user_a, user_b]
                    )
                )
            ).all()

        for internal_id, storage_path in rows:

            if storage_path:

                delete_document(
                    internal_id,
                    storage_path
                )

        with CloudSessionLocal.begin() as db:

            db.execute(
                delete(User).where(
                    User.telegram_user_id.in_(
                        [user_a, user_b]
                    )
                )
            )

        print("Temporary test data removed.")


if __name__ == "__main__":
    main()
