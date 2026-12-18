
from backend.config import config

from backend.tools.user_gmail_tool import (
    get_gmail_profile,
    get_user_latest_emails,
    get_user_unread_emails
)

from backend.services.google_account_service import (
    get_google_account
)


def main():

    user_id = int(
        config.TELEGRAM_ALLOWED_USER_ID
    )

    account = get_google_account(user_id)

    assert account is not None, (
        "Connect your Google account first."
    )

    print("Testing individual Gmail access...\n")

    profile = get_gmail_profile(user_id)

    assert profile["email"].lower() == (
        account["google_email"].lower()
    )

    print("Google account identity: PASSED")

    latest = get_user_latest_emails(
        user_id,
        max_results=5
    )

    print("Latest emails retrieved:", len(latest))

    unread = get_user_unread_emails(
        user_id,
        max_results=5
    )

    print("Unread emails retrieved:", len(unread))

    print("\nIndividual Gmail test completed!")


if __name__ == "__main__":
    main()
