
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from backend.services.google_token_service import (
    get_valid_google_tokens
)


GMAIL_SCOPE = (
    "https://www.googleapis.com/auth/gmail.readonly"
)

CALENDAR_SCOPE = (
    "https://www.googleapis.com/auth/calendar.readonly"
)


def get_user_google_credentials(
    telegram_user_id: int,
    required_scope: str
):

    tokens = get_valid_google_tokens(
        telegram_user_id
    )

    scopes = tokens.get("scope", "").split()

    if required_scope not in scopes:
        raise PermissionError(
            "Required Google permission is missing."
        )

    credentials = Credentials(
        token=tokens["access_token"],
        scopes=scopes
    )

    return credentials


def get_user_gmail_service(
    telegram_user_id: int
):

    credentials = get_user_google_credentials(
        telegram_user_id,
        GMAIL_SCOPE
    )

    return build(
        "gmail",
        "v1",
        credentials=credentials,
        cache_discovery=False
    )


def get_user_calendar_service(
    telegram_user_id: int
):

    credentials = get_user_google_credentials(
        telegram_user_id,
        CALENDAR_SCOPE
    )

    return build(
        "calendar",
        "v3",
        credentials=credentials,
        cache_discovery=False
    )
