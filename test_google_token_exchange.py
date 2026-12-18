
from unittest.mock import patch, Mock

from backend.services.google_oauth_service import (
    complete_google_authorization,
    exchange_authorization_code,
    verify_google_identity
)


def test_google_token_exchange():

    print("Testing Google token exchange...\n")

    sample_response = {
        "access_token": "sample_access_token",
        "refresh_token": "sample_refresh_token",
        "id_token": "sample_id_token",
        "expires_in": 3600,
        "token_type": "Bearer",
        "scope": (
            "openid "
            "https://www.googleapis.com/auth/userinfo.email "
            "https://www.googleapis.com/auth/gmail.readonly "
            "https://www.googleapis.com/auth/calendar.readonly"
        )
    }

    mock_response = Mock()

    mock_response.status_code = 200
    mock_response.json.return_value = sample_response.copy()

    with patch(
        "backend.services.google_oauth_service.requests.post",
        return_value=mock_response
    ) as mock_post:

        tokens = exchange_authorization_code(
            "sample_code",
            "sample_verifier"
        )

        assert tokens["access_token"] == "sample_access_token"
        assert tokens["refresh_token"] == "sample_refresh_token"
        assert "expires_at" in tokens

        payload = mock_post.call_args.kwargs["data"]

        assert payload["grant_type"] == "authorization_code"
        assert payload["code_verifier"] == "sample_verifier"

        print("Authorization code exchange: PASSED")
        print("PKCE verifier transmission: PASSED")
        print("Token expiry calculation: PASSED")

    identity_response = {
        "iss": "https://accounts.google.com",
        "email": "test@example.com",
        "email_verified": True,
        "sub": "123456789"
    }

    with patch(
        "backend.services.google_oauth_service.id_token.verify_oauth2_token",
        return_value=identity_response
    ):

        identity = verify_google_identity(
            "sample_id_token"
        )

        assert identity["google_email"] == "test@example.com"
        assert identity["google_subject"] == "123456789"

        print("Google identity verification: PASSED")

        with patch(
            "backend.services.google_oauth_service.requests.post",
            return_value=mock_response
        ):

            result = complete_google_authorization(
                "sample_code",
                "sample_verifier"
            )

            assert result["google_email"] == "test@example.com"

            assert result["tokens"]["refresh_token"] == (
                "sample_refresh_token"
            )

            assert "id_token" not in result["tokens"]

            print("Combined authorization service: PASSED")

    mock_response.status_code = 400

    with patch(
        "backend.services.google_oauth_service.requests.post",
        return_value=mock_response
    ):

        try:

            exchange_authorization_code(
                "invalid_code",
                "sample_verifier"
            )

        except ValueError:

            print("Invalid authorization rejection: PASSED")

        else:

            raise AssertionError(
                "Invalid authorization was accepted."
            )

    mock_response.status_code = 200

    missing_scope = sample_response.copy()
    missing_scope["scope"] = "openid"

    mock_response.json.return_value = missing_scope

    with patch(
        "backend.services.google_oauth_service.requests.post",
        return_value=mock_response
    ):

        try:

            exchange_authorization_code(
                "sample_code",
                "sample_verifier"
            )

        except ValueError:

            print("Missing permissions rejection: PASSED")

        else:

            raise AssertionError(
                "Missing permissions were accepted."
            )

    with patch(
        "backend.services.google_oauth_service.id_token.verify_oauth2_token",
        return_value={
            **identity_response,
            "email_verified": False
        }
    ):

        try:

            verify_google_identity("sample_id_token")

        except ValueError:

            print("Unverified email rejection: PASSED")

        else:

            raise AssertionError(
                "Unverified email was accepted."
            )

    print("\nAll Google token exchange tests passed!")


if __name__ == "__main__":

    test_google_token_exchange()
