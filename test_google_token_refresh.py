
from datetime import datetime, timedelta, timezone

from unittest.mock import patch, Mock

from backend.services.google_token_service import (
    is_token_valid,
    refresh_google_tokens,
    GoogleReconnectRequired
)


def test_google_token_refresh():

    print("Testing Google token refresh...\n")

    tokens = {
        "access_token": "sample_access_token",
        "refresh_token": "sample_refresh_token",
        "token_type": "Bearer",
        "scope": (
            "https://www.googleapis.com/auth/gmail.readonly "
            "https://www.googleapis.com/auth/calendar.readonly"
        ),
        "expires_at": (
            datetime.now(timezone.utc)
            + timedelta(hours=1)
        ).isoformat()
    }

    assert is_token_valid(tokens)

    print("Valid token detection: PASSED")

    expired_tokens = tokens.copy()

    expired_tokens["expires_at"] = (
        datetime.now(timezone.utc)
        - timedelta(minutes=10)
    ).isoformat()

    assert not is_token_valid(expired_tokens)

    print("Expired token detection: PASSED")

    near_expiry = tokens.copy()

    near_expiry["expires_at"] = (
        datetime.now(timezone.utc)
        + timedelta(minutes=2)
    ).isoformat()

    assert not is_token_valid(near_expiry)

    print("Token expiry buffer: PASSED")

    mock_response = Mock()

    mock_response.status_code = 200

    mock_response.json.return_value = {
        "access_token": "new_access_token",
        "expires_in": 3600,
        "token_type": "Bearer"
    }

    with patch(
        "backend.services.google_token_service.requests.post",
        return_value=mock_response
    ):

        refreshed = refresh_google_tokens(
            expired_tokens
        )

        assert refreshed["access_token"] == (
            "new_access_token"
        )

        assert refreshed["refresh_token"] == (
            "sample_refresh_token"
        )

        assert is_token_valid(refreshed)

        print("Automatic token refresh: PASSED")
        print("Refresh token preservation: PASSED")
        print("New token expiry: PASSED")

    mock_response.status_code = 400

    mock_response.json.return_value = {
        "error": "invalid_grant"
    }

    with patch(
        "backend.services.google_token_service.requests.post",
        return_value=mock_response
    ):

        try:

            refresh_google_tokens(expired_tokens)

        except GoogleReconnectRequired:

            print("Revoked token detection: PASSED")

        else:

            raise AssertionError(
                "Revoked token was accepted."
            )

    print("\nAll Google token refresh tests passed!")


if __name__ == "__main__":

    test_google_token_refresh()
