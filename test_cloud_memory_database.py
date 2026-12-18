
from uuid import uuid4
from sqlalchemy import select

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    Conversation,
    ConversationMessage,
    UserMemory
)


def main():

    telegram_user_id = -(uuid4().int % 10**15 + 1)

    with CloudSessionLocal() as db:

        try:

            user = User(
                telegram_user_id=telegram_user_id,
                username="memory_test_user",
                is_active=True
            )

            db.add(user)
            db.flush()

            print("User creation: PASSED")

            conversation = Conversation(
                user_id=user.id,
                session_id=str(uuid4()),
                title="Test conversation",
                is_active=True
            )

            db.add(conversation)
            db.flush()

            print("Conversation creation: PASSED")

            message = ConversationMessage(
                conversation_id=conversation.id,
                role="user",
                content="What is artificial intelligence?"
            )

            db.add(message)
            db.flush()

            print("Conversation message storage: PASSED")

            memory = UserMemory(
                user_id=user.id,
                content="I am learning artificial intelligence.",
                category="education",
                embedding=[1.0] + [0.0] * 383,
                embedding_model=(
                    "sentence-transformers/all-MiniLM-L6-v2"
                ),
                source="explicit"
            )

            db.add(memory)
            db.flush()

            print("Vector memory storage: PASSED")

            saved_memory = db.execute(
                select(UserMemory).where(
                    UserMemory.user_id == user.id
                )
            ).scalar_one()

            assert saved_memory.content == memory.content

            assert len(saved_memory.embedding) == 384

            print("Memory retrieval: PASSED")

            print("\nCloud memory database test passed!")

        finally:

            db.rollback()

            print("Temporary test data rolled back.")


if __name__ == "__main__":
    main()
