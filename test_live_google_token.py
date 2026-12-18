
from backend.config import config

from backend.services.google_token_service import (
    get_valid_google_tokens,
    is_token_valid,
    GoogleReconnectRequired
)


def main():

    telegram_user_id = int(
        config.TELEGRAM_ALLOWED_USER_ID
    )

    try:

        tokens = get_valid_google_tokens(
            telegram_user_id
        )

        print("Google credentials retrieved successfully.")

        print(
            "Access token available:",
            bool(tokens.get("access_token"))
        )

        print(
            "Refresh token available:",
            bool(tokens.get("refresh_token"))
        )

        print(
            "Token valid:",
            is_token_valid(tokens)
        )

        print(
            "Expires at:",
            tokens.get("expires_at")
        )

        print("\nLive Google credential test completed!")

    except GoogleReconnectRequired:

        print(
            "Google account needs to be connected again."
        )

    except Exception as error:

        print("Test failed:", type(error).__name__)


if __name__ == "__main__":

    main()
