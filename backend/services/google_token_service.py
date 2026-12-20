
from datetime import datetime, timedelta, timezone

import requests

from sqlalchemy import select, update

from backend.config import config

from backend.database.cloud_connection import (
    CloudSessionLocal
)

from backend.database.cloud_models import (
    User,
    GoogleAccount
)

from backend.services.encryption_service import (
    encrypt_tokens,
    decrypt_tokens
)


GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"

TOKEN_EXPIRY_BUFFER_SECONDS = 300


class GoogleReconnectRequired(Exception):
    pass


def is_token_valid(tokens: dict) -> bool:

    if not tokens.get("access_token"):
        return False

    try:

        expires_at = datetime.fromisoformat(
            tokens["expires_at"]
        )

        if expires_at.tzinfo is None:
            return False

        current_time = datetime.now(timezone.utc)

        return expires_at > (
            current_time + timedelta(
                seconds=TOKEN_EXPIRY_BUFFER_SECONDS
            )
        )

    except (ValueError, KeyError, TypeError):

        return False


def refresh_google_tokens(tokens: dict):

    refresh_token = tokens.get("refresh_token")

    if not refresh_token:

        raise GoogleReconnectRequired(
            "Google account must be reconnected."
        )

    payload = {
        "client_id": config.GOOGLE_CLIENT_ID,
        "client_secret": config.GOOGLE_CLIENT_SECRET,
        "refresh_token": refresh_token,
        "grant_type": "refresh_token"
    }

    try:

        response = requests.post(
            GOOGLE_TOKEN_URL,
            data=payload,
            timeout=30,
            allow_redirects=False
        )

    except requests.RequestException:

        raise RuntimeError(
            "Unable to contact Google."
        ) from None

    try:
        result = response.json()
    except ValueError:
        raise RuntimeError(
            "Invalid response from Google."
        ) from None

    if not isinstance(result, dict):
        raise RuntimeError("Invalid Google response.")

    if response.status_code != 200:

        if result.get("error") == "invalid_grant":

            raise GoogleReconnectRequired(
                "Google authorization has expired "
                "or has been revoked."
            )

        raise RuntimeError(
            "Google token refresh failed."
        )

    if not result.get("access_token"):

        raise RuntimeError(
            "Google did not return an access token."
        )

    expires_in = int(
        result.get("expires_in", 0)
    )

    if expires_in <= 0:
        raise RuntimeError("Invalid token expiry.")

    token_type = result.get(
        "token_type",
        tokens.get("token_type", "Bearer")
    )

    if token_type.lower() != "bearer":
        raise RuntimeError("Invalid token type.")

    updated_tokens = tokens.copy()

    updated_tokens["access_token"] = (
        result["access_token"]
    )

    updated_tokens["refresh_token"] = (
        result.get("refresh_token")
        or refresh_token
    )

    updated_tokens["token_type"] = token_type

    updated_tokens["scope"] = result.get(
        "scope",
        tokens.get("scope", "")
    )

    required_scopes = {
        "https://www.googleapis.com/auth/gmail.readonly",
        "https://www.googleapis.com/auth/calendar.readonly"
    }

    granted_scopes = set(
        updated_tokens["scope"].split()
    )

    if not required_scopes.issubset(granted_scopes):

        raise GoogleReconnectRequired(
            "Required Google permissions are missing."
        )

    updated_tokens["expires_at"] = (
        datetime.now(timezone.utc)
        + timedelta(seconds=expires_in)
    ).isoformat()

    return updated_tokens


def get_valid_google_tokens(telegram_user_id: int):

    with CloudSessionLocal() as db:

        account = db.execute(
            select(GoogleAccount)
            .join(
                User,
                GoogleAccount.user_id == User.id
            )
            .where(
                User.telegram_user_id == telegram_user_id,
                User.is_active.is_(True)
            )
        ).scalar_one_or_none()

        if account is None:

            raise GoogleReconnectRequired(
                "Google account is not connected."
            )

        account_id = account.id

        user_id = account.user_id

        old_encrypted_tokens = account.encrypted_tokens

    tokens = decrypt_tokens(
        old_encrypted_tokens
    )

    refresh_required = not is_token_valid(tokens)

    if refresh_required:

        tokens = refresh_google_tokens(tokens)

        encrypted_tokens = encrypt_tokens(tokens)

    with CloudSessionLocal.begin() as db:

        # Revalidate and lock the original user
        user = db.execute(
            select(User).where(
                User.id == user_id,
                User.telegram_user_id == telegram_user_id,
                User.is_active.is_(True)
            ).with_for_update()
        ).scalar_one_or_none()

        if user is None:

            raise GoogleReconnectRequired(
                "Google connection is no longer available."
            )

        # Verify that the account has not changed
        account = db.execute(
            select(GoogleAccount).where(
                GoogleAccount.id == account_id,
                GoogleAccount.user_id == user_id
            ).with_for_update()
        ).scalar_one_or_none()

        if account is None:

            raise GoogleReconnectRequired(
                "Google account is no longer connected."
            )

        if account.encrypted_tokens != old_encrypted_tokens:

            raise RuntimeError(
                "Google connection changed. "
                "Please retry your request."
            )

        if refresh_required:

            account.encrypted_tokens = encrypted_tokens

    return tokens
