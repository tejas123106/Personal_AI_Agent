
from urllib.parse import urlparse, parse_qs

from sqlalchemy import delete

from backend.config import config

from backend.services.user_service import (
    register_user
)

from backend.services.google_oauth_service import (
    generate_google_login_url,
    GOOGLE_SCOPES
)

from backend.services.oauth_session_service import (
    consume_oauth_session,
    generate_code_challenge
)

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import User


TEST_USER_ID = -999999701


def test_google_oauth():

    print("Testing Google OAuth URL generation...\n")

    try:

        register_user(
            telegram_user_id=TEST_USER_ID,
            username="google_oauth_test"
        )

        print("User registration: PASSED")

        result = generate_google_login_url(
            TEST_USER_ID
        )

        url = result["authorization_url"]

        parsed_url = urlparse(url)

        params = parse_qs(parsed_url.query)

        assert parsed_url.scheme == "https"

        assert parsed_url.netloc == "accounts.google.com"

        assert parsed_url.path == "/o/oauth2/v2/auth"

        print("Google authorization URL: PASSED")

        assert params["client_id"][0] == (
            config.GOOGLE_CLIENT_ID
        )

        assert params["redirect_uri"][0] == (
            config.GOOGLE_REDIRECT_URI
        )

        print("OAuth configuration: PASSED")

        assert params["response_type"][0] == "code"

        assert params["access_type"][0] == "offline"

        print("Persistent login configuration: PASSED")

        scopes = params["scope"][0].split()

        assert set(scopes) == set(GOOGLE_SCOPES)

        print("Google permission scopes: PASSED")

        assert "client_secret" not in params

        assert "code_verifier" not in params

        print("Sensitive credential protection: PASSED")

        assert params["code_challenge_method"][0] == "S256"

        session = consume_oauth_session(
            params["state"][0]
        )

        assert session is not None

        assert session["telegram_user_id"] == TEST_USER_ID

        assert generate_code_challenge(
            session["code_verifier"]
        ) == params["code_challenge"][0]

        print("OAuth state validation: PASSED")
        print("PKCE verification: PASSED")

        assert consume_oauth_session(
            params["state"][0]
        ) is None

        print("Session replay prevention: PASSED")

        print("\nAll Google OAuth URL tests passed!")

    finally:

        with CloudSessionLocal.begin() as db:

            db.execute(
                delete(User).where(
                    User.telegram_user_id == TEST_USER_ID
                )
            )

        print("Test data cleaned up.")


if __name__ == "__main__":

    test_google_oauth()
