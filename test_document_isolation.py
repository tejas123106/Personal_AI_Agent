
import uuid

from sqlalchemy import delete

from backend.config import config

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    Document,
    DocumentChunk
)

from backend.services.document_management_service import (
    list_documents,
    get_document_details
)

from backend.services.cloud_retrieval_service import (
    retrieve_cloud_documents
)


def main():

    telegram_a = -(uuid.uuid4().int % 10**15 + 1)
    telegram_b = -(uuid.uuid4().int % 10**15 + 1)

    try:

        # Create temporary test users and documents.

        with CloudSessionLocal.begin() as db:

            user_a = User(
                telegram_user_id=telegram_a,
                first_name="Isolation Test A",
                is_active=True
            )

            user_b = User(
                telegram_user_id=telegram_b,
                first_name="Isolation Test B",
                is_active=True
            )

            db.add_all([user_a, user_b])
            db.flush()

            document_a = Document(
                user_id=user_a.id,
                filename="user_a_test.txt",
                file_type=".txt",
                file_size=100,
                status="ready",
                total_chunks=1,
                embedding_model=config.CLOUD_EMBEDDING_MODEL
            )

            document_b = Document(
                user_id=user_b.id,
                filename="user_b_test.txt",
                file_type=".txt",
                file_size=100,
                status="ready",
                total_chunks=1,
                embedding_model=config.CLOUD_EMBEDDING_MODEL
            )

            db.add_all([document_a, document_b])
            db.flush()

            document_a_id = document_a.id
            document_b_id = document_b.id

            embedding = [1.0] + [0.0] * 383

            db.add_all([

                DocumentChunk(
                    document_id=document_a_id,
                    chunk_index=0,
                    content="Private test document of User A.",
                    embedding=embedding,
                    chunk_metadata={}
                ),

                DocumentChunk(
                    document_id=document_b_id,
                    chunk_index=0,
                    content="Private test document of User B.",
                    embedding=embedding,
                    chunk_metadata={}
                )

            ])

        print("Temporary test data created.")

        # Test 1: User-specific document listing.

        documents_a = list_documents(telegram_a)
        documents_b = list_documents(telegram_b)

        assert len(documents_a) == 1
        assert len(documents_b) == 1

        assert documents_a[0]["filename"] == "user_a_test.txt"
        assert documents_b[0]["filename"] == "user_b_test.txt"

        print("Document listing isolation: PASSED")

        # Test 2: Own document access.

        details_a = get_document_details(
            telegram_a,
            document_a_id
        )

        details_b = get_document_details(
            telegram_b,
            document_b_id
        )

        assert details_a is not None
        assert details_b is not None

        print("Own document access: PASSED")

        # Test 3: Cross-user document access.

        for telegram_id, foreign_document_id in [
            (telegram_a, document_b_id),
            (telegram_b, document_a_id)
        ]:

            try:

                result = get_document_details(
                    telegram_id,
                    foreign_document_id
                )

            except PermissionError:

                continue

            assert result is None, (
                "Cross-user document access detected."
            )

        print("Cross-user document access: PASSED")

        # Test 4: Cross-user vector retrieval.

        from unittest.mock import patch

        with patch(
            "backend.services.cloud_retrieval_service.generate_embedding",
            return_value=embedding
        ):

            results_a = retrieve_cloud_documents(
                telegram_user_id=telegram_a,
                question="Private test document",
                document_id=document_b_id
            )

            results_b = retrieve_cloud_documents(
                telegram_user_id=telegram_b,
                question="Private test document",
                document_id=document_a_id
            )

            assert not results_a
            assert not results_b

            print("Cross-user vector retrieval: PASSED")

            # Test 5: Verify valid retrieval still works.

            own_results = retrieve_cloud_documents(
                telegram_user_id=telegram_a,
                question="Private test document",
                document_id=document_a_id
            )

            assert own_results
            assert all(
                item["document_id"] == document_a_id
                for item in own_results
            )

            print("Own document retrieval: PASSED")

        print("\nAll document isolation tests passed.")

    finally:

        # Delete only temporary test users and their
        # associated test documents through FK cascades.

        with CloudSessionLocal.begin() as db:

            db.execute(
                delete(User).where(
                    User.telegram_user_id.in_(
                        [telegram_a, telegram_b]
                    )
                )
            )

        print("Temporary test data cleaned up.")


if __name__ == "__main__":

    main()
