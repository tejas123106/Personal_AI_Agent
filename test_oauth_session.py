
from datetime import datetime, timedelta, timezone

from sqlalchemy import select, delete, update

from backend.services.user_service import register_user

from backend.services.oauth_session_service import (
    create_oauth_session,
    consume_oauth_session,
    cleanup_expired_sessions,
    cancel_oauth_sessions,
    generate_code_challenge,
    hash_state
)

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    OAuthSession
)


TEST_USER_A = -999999801
TEST_USER_B = -999999802


def test_oauth_sessions():

    print("Testing OAuth session management...\n")

    try:

        register_user(
            telegram_user_id=TEST_USER_A,
            username="oauth_test_a"
        )

        register_user(
            telegram_user_id=TEST_USER_B,
            username="oauth_test_b"
        )

        print("User registration: PASSED")

        session_a = create_oauth_session(
            TEST_USER_A
        )

        session_b = create_oauth_session(
            TEST_USER_B
        )

        assert session_a["state"] != session_b["state"]

        print("Unique session generation: PASSED")

        with CloudSessionLocal() as db:

            stored = db.execute(
                select(OAuthSession).where(
                    OAuthSession.state_hash ==
                    hash_state(session_a["state"])
                )
            ).scalar_one()

            assert stored.state_hash != session_a["state"]

        print("Hashed state storage: PASSED")

        result_a = consume_oauth_session(
            session_a["state"]
        )

        assert result_a is not None

        assert result_a["telegram_user_id"] == TEST_USER_A

        assert generate_code_challenge(
            result_a["code_verifier"]
        ) == session_a["code_challenge"]

        print("PKCE verification: PASSED")

        assert consume_oauth_session(
            session_a["state"]
        ) is None

        print("Replay prevention: PASSED")

        result_b = consume_oauth_session(
            session_b["state"]
        )

        assert result_b["telegram_user_id"] == TEST_USER_B

        print("Separate user sessions: PASSED")

        assert consume_oauth_session(
            "invalid_state"
        ) is None

        print("Invalid state rejection: PASSED")

        old_session = create_oauth_session(
            TEST_USER_A
        )

        new_session = create_oauth_session(
            TEST_USER_A
        )

        assert consume_oauth_session(
            old_session["state"]
        ) is None

        print("Previous session invalidation: PASSED")

        with CloudSessionLocal.begin() as db:

            db.execute(
                update(OAuthSession)
                .where(
                    OAuthSession.state_hash ==
                    hash_state(new_session["state"])
                )
                .values(
                    expires_at=datetime.now(
                        timezone.utc
                    ) - timedelta(minutes=1)
                )
            )

        assert consume_oauth_session(
            new_session["state"]
        ) is None

        print("Expired session rejection: PASSED")

        cancelled = create_oauth_session(
            TEST_USER_A
        )

        assert cancel_oauth_sessions(TEST_USER_A)

        assert consume_oauth_session(
            cancelled["state"]
        ) is None

        print("Session cancellation: PASSED")

        expired = create_oauth_session(
            TEST_USER_B
        )

        with CloudSessionLocal.begin() as db:

            db.execute(
                update(OAuthSession)
                .where(
                    OAuthSession.state_hash ==
                    hash_state(expired["state"])
                )
                .values(
                    expires_at=datetime.now(
                        timezone.utc
                    ) - timedelta(minutes=1)
                )
            )

        assert cleanup_expired_sessions() >= 1

        assert consume_oauth_session(
            expired["state"]
        ) is None

        print("Expired session cleanup: PASSED")

        print("\nAll OAuth session tests passed!")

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

    test_oauth_sessions()
