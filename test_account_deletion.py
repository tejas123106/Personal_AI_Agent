
import uuid

from unittest.mock import patch

from sqlalchemy import select, delete

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    Document,
    DocumentChunk,
    UserMemory,
    Conversation,
    ConversationMessage
)

from backend.services.account_deletion_service import (
    delete_user_account
)

from backend.config import config


def main():

    telegram_a = -(uuid.uuid4().int % 10**15 + 1)
    telegram_b = -(uuid.uuid4().int % 10**15 + 1)

    try:

        # Create two temporary users.

        with CloudSessionLocal.begin() as db:

            user_a = User(
                telegram_user_id=telegram_a,
                first_name="Deletion Test A",
                is_active=True
            )

            user_b = User(
                telegram_user_id=telegram_b,
                first_name="Deletion Test B",
                is_active=True
            )

            db.add_all([user_a, user_b])
            db.flush()

            user_a_id = user_a.id
            user_b_id = user_b.id

            embedding = [1.0] + [0.0] * 383

            # Create temporary document.

            storage_path = (
                f"{user_a_id}/test-deletion.txt"
            )

            document = Document(
                user_id=user_a_id,
                filename="test-deletion.txt",
                file_type=".txt",
                file_size=100,
                storage_path=storage_path,
                status="ready",
                total_chunks=1,
                embedding_model=config.CLOUD_EMBEDDING_MODEL
            )

            db.add(document)
            db.flush()

            document_id = document.id

            db.add(
                DocumentChunk(
                    document_id=document_id,
                    chunk_index=0,
                    content="Temporary test document.",
                    embedding=embedding,
                    chunk_metadata={}
                )
            )

            # Create temporary memory.

            db.add(
                UserMemory(
                    user_id=user_a_id,
                    content="Temporary test memory.",
                    category="general",
                    embedding=embedding,
                    embedding_model=config.CLOUD_EMBEDDING_MODEL,
                    source="explicit"
                )
            )

            # Create temporary conversation.

            conversation = Conversation(
                user_id=user_a_id,
                session_id=str(uuid.uuid4()),
                title="Deletion test",
                is_active=True
            )

            db.add(conversation)
            db.flush()

            conversation_id = conversation.id

            db.add(
                ConversationMessage(
                    conversation_id=conversation_id,
                    role="user",
                    content="Temporary test message."
                )
            )

        print("Temporary test accounts created.")

        # Simulate storage failure.

        with patch(
            "backend.services.account_deletion_service."
            "delete_storage_document",
            side_effect=RuntimeError("Simulated failure")
        ):

            try:

                delete_user_account(telegram_a)

            except RuntimeError:

                pass

            else:

                raise AssertionError(
                    "Storage failure was not handled."
                )

        # Verify account remains inactive.

        with CloudSessionLocal() as db:

            user = db.get(User, user_a_id)

            assert user is not None
            assert user.is_active is False

            assert db.get(Document, document_id) is not None

        print("Storage failure protection: PASSED")

        # Retry deletion with mocked storage.

        with patch(
            "backend.services.account_deletion_service."
            "delete_storage_document"
        ) as mock_delete:

            result = delete_user_account(telegram_a)

            assert result["status"] == "deleted"

            mock_delete.assert_called_once_with(
                user_a_id,
                storage_path
            )

        print("Account deletion request: PASSED")

        # Verify database cascade deletion.

        with CloudSessionLocal() as db:

            assert db.get(User, user_a_id) is None

            assert db.get(
                Document,
                document_id
            ) is None

            chunks = db.execute(
                select(DocumentChunk).where(
                    DocumentChunk.document_id == document_id
                )
            ).scalars().all()

            assert not chunks

            print("Document and embedding deletion: PASSED")

            memories = db.execute(
                select(UserMemory).where(
                    UserMemory.user_id == user_a_id
                )
            ).scalars().all()

            assert not memories

            print("Memory deletion: PASSED")

            assert db.get(
                Conversation,
                conversation_id
            ) is None

            messages = db.execute(
                select(ConversationMessage).where(
                    ConversationMessage.conversation_id
                    == conversation_id
                )
            ).scalars().all()

            assert not messages

            print("Conversation deletion: PASSED")

            # Verify User B is unaffected.

            remaining_user = db.get(User, user_b_id)

            assert remaining_user is not None
            assert remaining_user.is_active is True

            print("Other user protection: PASSED")

        # Verify repeated deletion.

        result = delete_user_account(telegram_a)

        assert result["status"] == "not_found"

        print("Repeated deletion protection: PASSED")

        print("\nAll account deletion tests passed.")

    finally:

        # Remove only temporary test accounts.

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
