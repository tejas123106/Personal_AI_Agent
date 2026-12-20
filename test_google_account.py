
from sqlalchemy import select, delete
import uuid

from backend.services.user_service import register_user

from backend.services.google_account_service import (
    save_google_account,
    get_google_account,
    get_google_tokens,
    is_google_connected,
    remove_google_account
)

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    GoogleAccount
)


TEST_USER_A = -(uuid.uuid4().int % 10**15 + 1)
TEST_USER_B = -(uuid.uuid4().int % 10**15 + 1)


def test_google_account():

    print("Testing Google account storage...\n")

    try:

        register_user(
            telegram_user_id=TEST_USER_A,
            username="google_test_a",
            first_name="Test A"
        )

        register_user(
            telegram_user_id=TEST_USER_B,
            username="google_test_b",
            first_name="Test B"
        )

        print("Test user registration: PASSED")

        tokens_a = {
            "access_token": "sample_access_token_a",
            "refresh_token": "sample_refresh_token_a",
            "token_type": "Bearer"
        }

        tokens_b = {
            "access_token": "sample_access_token_b",
            "refresh_token": "sample_refresh_token_b",
            "token_type": "Bearer"
        }

        save_google_account(
            telegram_user_id=TEST_USER_A,
            google_email="test-a@example.com",
            google_subject="test_google_a",
            tokens=tokens_a
        )

        save_google_account(
            telegram_user_id=TEST_USER_B,
            google_email="test-b@example.com",
            google_subject="test_google_b",
            tokens=tokens_b
        )

        print("Google account storage: PASSED")

        account = get_google_account(TEST_USER_A)

        assert account["google_email"] == "test-a@example.com"
        assert "encrypted_tokens" not in account

        print("Account retrieval: PASSED")

        assert get_google_tokens(TEST_USER_A) == tokens_a
        assert get_google_tokens(TEST_USER_B) == tokens_b

        print("Token decryption: PASSED")
        print("Multi-user data isolation: PASSED")

        assert is_google_connected(TEST_USER_A)
        assert is_google_connected(TEST_USER_B)

        print("Connection status: PASSED")

        with CloudSessionLocal() as db:

            encrypted = db.execute(
                select(GoogleAccount.encrypted_tokens)
                .join(
                    User,
                    GoogleAccount.user_id == User.id
                )
                .where(
                    User.telegram_user_id == TEST_USER_A
                )
            ).scalar_one()

            assert tokens_a["access_token"] not in encrypted
            assert tokens_a["refresh_token"] not in encrypted

        print("Encrypted database storage: PASSED")

        tokens_a["access_token"] = "updated_access_token_a"

        save_google_account(
            telegram_user_id=TEST_USER_A,
            google_email="test-a@example.com",
            google_subject="test_google_a",
            tokens=tokens_a
        )

        assert get_google_tokens(TEST_USER_A) == tokens_a
        assert get_google_tokens(TEST_USER_B) == tokens_b

        print("Account update: PASSED")

        assert remove_google_account(TEST_USER_A)
        assert not is_google_connected(TEST_USER_A)
        assert is_google_connected(TEST_USER_B)

        print("Account removal: PASSED")

        print("\nAll Google account storage tests passed!")

    finally:

        with CloudSessionLocal.begin() as db:

            db.execute(
                delete(User).where(
                    User.telegram_user_id.in_(
                        [TEST_USER_A, TEST_USER_B]
                    )
                )
            )

        print("Test data cleaned up.")


if __name__ == "__main__":

    test_google_account()
