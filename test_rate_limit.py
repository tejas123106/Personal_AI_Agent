
from uuid import uuid4
from sqlalchemy import delete

from backend.config import config

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import User

from backend.services.rate_limit_service import (
    consume_usage,
    get_user_usage,
    RateLimitExceeded
)

from backend.services.resource_manager import (
    ai_request_slot
)


def main():

    user_a = -(uuid4().int % 10**15 + 1)
    user_b = -(uuid4().int % 10**15 + 1)

    original_limit = config.DAILY_CHAT_LIMIT
    original_enabled = config.RATE_LIMIT_ENABLED

    try:

        config.DAILY_CHAT_LIMIT = 3
        config.RATE_LIMIT_ENABLED = True

        with CloudSessionLocal.begin() as db:

            db.add_all([
                User(
                    telegram_user_id=user_a,
                    username="rate_test_a",
                    is_active=True
                ),
                User(
                    telegram_user_id=user_b,
                    username="rate_test_b",
                    is_active=True
                )
            ])

        for i in range(3):

            result = consume_usage(user_a, "chat")

            assert result["used"] == i + 1

        print("Usage tracking: PASSED")

        try:

            consume_usage(user_a, "chat")

        except RateLimitExceeded:

            print("Daily limit enforcement: PASSED")

        else:

            raise AssertionError(
                "Daily limit was not enforced."
            )

        usage = get_user_usage(user_a)

        assert usage["chat"]["remaining"] == 0

        print("Remaining usage calculation: PASSED")

        result = consume_usage(user_b, "chat")

        assert result["used"] == 1

        print("User usage isolation: PASSED")

        with ai_request_slot(user_a):

            try:

                with ai_request_slot(user_a):
                    pass

            except RateLimitExceeded:

                print("Concurrent request blocking: PASSED")

            else:

                raise AssertionError(
                    "Concurrent request was allowed."
                )

        with ai_request_slot(user_a):
            pass

        print("Resource release: PASSED")

        print("\nAll rate limit tests passed!")

    finally:

        config.DAILY_CHAT_LIMIT = original_limit
        config.RATE_LIMIT_ENABLED = original_enabled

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
