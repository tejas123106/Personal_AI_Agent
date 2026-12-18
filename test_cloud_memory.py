
from uuid import uuid4

from sqlalchemy import delete

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import User

from backend.services.cloud_memory_service import (
    save_memory,
    list_memories,
    search_memories,
    delete_memory,
    delete_all_memories
)

def main():

    user_a = -(uuid4().int % 10**15 + 1)
    user_b = -(uuid4().int % 10**15 + 1)

    try:

        with CloudSessionLocal.begin() as db:

            db.add_all([
                User(
                    telegram_user_id=user_a,
                    username="memory_test_a",
                    is_active=True
                ),
                User(
                    telegram_user_id=user_b,
                    username="memory_test_b",
                    is_active=True
                )
            ])

        print("Test users created: PASSED")

        content = "My favourite programming language is Python."

        result = save_memory(user_a, content)

        memory_id = result["memory_id"]

        assert result["status"] == "saved"

        print("Memory storage: PASSED")

        duplicate = save_memory(user_a, content)

        assert duplicate["status"] == "already_exists"

        print("Duplicate detection: PASSED")

        memories = list_memories(user_a)

        assert len(memories) == 1

        print("Memory listing: PASSED")

        results = search_memories(user_a, content)

        assert results
        assert results[0]["memory_id"] == memory_id

        print("Semantic retrieval: PASSED")

        assert list_memories(user_b) == []

        assert search_memories(user_b, content) == []

        print("Cross-user retrieval blocked: PASSED")

        assert delete_memory(user_b, memory_id) is False

        print("Cross-user deletion blocked: PASSED")

        assert delete_memory(user_a, memory_id) is True

        assert list_memories(user_a) == []

        print("Memory deletion: PASSED")

        save_memory(user_a, "I prefer Python.")
        save_memory(user_a, "I am learning AI.")

        count = delete_all_memories(user_a)

        assert count == 2
        assert list_memories(user_a) == []

        print("Delete all memories: PASSED")

        print("\nAll cloud memory tests passed!")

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