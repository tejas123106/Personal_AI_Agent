
from uuid import uuid4

from sqlalchemy import delete

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import User

from backend.services.cloud_conversation_service import (
    get_conversation_history,
    save_conversation_turn,
    reset_conversation,
    count_conversation_messages
)


def main():

    print("Testing cloud conversation service...\n")

    user_a = -(uuid4().int % 10**15 + 1)
    user_b = -(uuid4().int % 10**15 + 1)

    try:

        with CloudSessionLocal.begin() as db:

            db.add_all([
                User(
                    telegram_user_id=user_a,
                    username="conversation_test_a",
                    is_active=True
                ),
                User(
                    telegram_user_id=user_b,
                    username="conversation_test_b",
                    is_active=True
                )
            ])

        print("Test users created: PASSED")

        history = get_conversation_history(user_a)

        assert history["messages"] == []

        session_id = history["session_id"]

        print("Conversation creation: PASSED")

        save_conversation_turn(
            telegram_user_id=user_a,
            session_id=session_id,
            user_message="My favourite language is Python.",
            assistant_message="Python is a great language."
        )

        print("Message storage: PASSED")

        history = get_conversation_history(user_a)

        assert len(history["messages"]) == 2

        assert history["messages"][0]["role"] == "user"

        assert history["messages"][1]["role"] == "assistant"

        print("Conversation retrieval: PASSED")

        assert count_conversation_messages(user_a) == 2

        print("Message count: PASSED")

        other_history = get_conversation_history(user_b)

        assert other_history["messages"] == []

        print("Cross-user isolation: PASSED")

        try:

            save_conversation_turn(
                telegram_user_id=user_b,
                session_id=session_id,
                user_message="Unauthorized test",
                assistant_message="Unauthorized test"
            )

        except RuntimeError:

            print("Cross-user write blocked: PASSED")

        else:

            raise AssertionError(
                "Cross-user write was not blocked."
            )

        result = reset_conversation(user_a)

        assert result["status"] == "success"

        assert result["session_id"] != session_id

        assert count_conversation_messages(user_a) == 0

        print("Conversation reset: PASSED")

        try:

            save_conversation_turn(
                telegram_user_id=user_a,
                session_id=session_id,
                user_message="Old message",
                assistant_message="Old response"
            )

        except RuntimeError:

            print("Expired session blocked: PASSED")

        else:

            raise AssertionError(
                "Old session was not blocked."
            )

        print("\nAll conversation tests passed!")

    finally:

        with CloudSessionLocal.begin() as db:

            db.execute(
                delete(User)
                .where(
                    User.telegram_user_id.in_(
                        [user_a, user_b]
                    )
                )
            )

        print("Temporary test data removed.")


if __name__ == "__main__":

    main()
