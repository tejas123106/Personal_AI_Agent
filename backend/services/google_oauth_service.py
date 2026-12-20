
import requests

from datetime import datetime, timedelta, timezone

from google.oauth2 import id_token
from google.auth.transport.requests import Request

from urllib.parse import urlencode

from backend.config import config

from backend.services.oauth_session_service import (
    create_oauth_session
)



GOOGLE_AUTH_URL = (
    "https://accounts.google.com/o/oauth2/v2/auth"
)

GOOGLE_TOKEN_URL = (
    "https://oauth2.googleapis.com/token"
)

GOOGLE_SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/calendar.readonly"
]


def validate_google_config():

    # Public Google access restriction
    if config.PUBLIC_MODE and not config.PUBLIC_GOOGLE_ENABLED:

        raise PermissionError(
            "Google integration is disabled in public mode."
        )

    required_config = {
        "GOOGLE_CLIENT_ID": config.GOOGLE_CLIENT_ID,
        "GOOGLE_CLIENT_SECRET": config.GOOGLE_CLIENT_SECRET,
        "GOOGLE_REDIRECT_URI": config.GOOGLE_REDIRECT_URI
    }

    for name, value in required_config.items():

        if not value:

            raise ValueError(
                f"{name} is not configured."
            )


def generate_google_login_url(
    telegram_user_id: int
):

    validate_google_config()

    session = create_oauth_session(
        telegram_user_id
    )

    parameters = {
        "client_id": config.GOOGLE_CLIENT_ID,
        "redirect_uri": config.GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": " ".join(GOOGLE_SCOPES),
        "access_type": "offline",
        "prompt": "consent select_account",
        "state": session["state"],
        "code_challenge": session["code_challenge"],
        "code_challenge_method": "S256"
    }

    authorization_url = (
        f"{GOOGLE_AUTH_URL}?"
        f"{urlencode(parameters)}"
    )

    return {
        "authorization_url": authorization_url,
        "expires_at": session["expires_at"]
    }


def exchange_authorization_code(
    code: str,
    code_verifier: str
):

    validate_google_config()

    if not code or not code_verifier:
        raise ValueError(
            "Authorization code or verifier is missing."
        )

    payload = {
        "code": code,
        "client_id": config.GOOGLE_CLIENT_ID,
        "client_secret": config.GOOGLE_CLIENT_SECRET,
        "redirect_uri": config.GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
        "code_verifier": code_verifier
    }

    try:

        response = requests.post(
            GOOGLE_TOKEN_URL,
            data=payload,
            timeout=30,
            allow_redirects=False
        )

    except requests.RequestException:

        raise ValueError(
            "Unable to contact Google."
        ) from None

    if response.status_code != 200:

        print("Google Token Exchange Failed")
        print("Status Code:", response.status_code)

        try:
            error_data = response.json()
            error_code = error_data.get("error", "unknown")

            allowed_errors = {
            "invalid_client",
            "invalid_grant",
            "redirect_uri_mismatch",
            "unauthorized_client",
            "invalid_request",
            "invalid_scope"
        }

            print(
            "Google Error:",
            error_code if error_code in allowed_errors
            else "unknown"
        )

        except ValueError:
            print("Unable to parse Google error response.")

        raise ValueError(
        "Google authorization code exchange failed."
    )

    tokens = response.json()

    required_fields = [
        "access_token",
        "refresh_token",
        "id_token",
        "expires_in"
    ]

    for field in required_fields:

        if not tokens.get(field):

            raise ValueError(
                f"Google response is missing {field}."
            )

    if tokens.get("token_type", "").lower() != "bearer":
        raise ValueError("Invalid token type.")

    granted_scopes = set(
        tokens.get("scope", "").split()
    )

    required_scopes = {
        "https://www.googleapis.com/auth/gmail.readonly",
        "https://www.googleapis.com/auth/calendar.readonly"
    }

    if not required_scopes.issubset(granted_scopes):

        raise ValueError(
            "Required Google permissions were not granted."
        )

    expires_in = int(tokens["expires_in"])

    if expires_in <= 0:
        raise ValueError("Invalid token expiry.")

    expires_at = datetime.now(
        timezone.utc
    ) + timedelta(
        seconds=expires_in
    )

    tokens["expires_at"] = expires_at.isoformat()

    return tokens


def verify_google_identity(google_id_token: str):

    if not google_id_token:

        raise ValueError(
            "Google ID token is missing."
        )

    try:

        identity = id_token.verify_oauth2_token(
            google_id_token,
            Request(),
            config.GOOGLE_CLIENT_ID
        )

    except Exception:

        raise ValueError(
            "Google identity verification failed."
        ) from None

    valid_issuers = [
        "accounts.google.com",
        "https://accounts.google.com"
    ]

    if identity.get("iss") not in valid_issuers:

        raise ValueError(
            "Invalid Google token issuer."
        )

    if identity.get("email_verified") is not True:

        raise ValueError(
            "Google email is not verified."
        )

    google_email = identity.get("email")

    google_subject = identity.get("sub")

    if not google_email or not google_subject:

        raise ValueError(
            "Google account information is incomplete."
        )

    return {
        "google_email": google_email,
        "google_subject": google_subject
    }


def complete_google_authorization(
    code: str,
    code_verifier: str
):

    tokens = exchange_authorization_code(
        code,
        code_verifier
    )

    identity = verify_google_identity(
        tokens["id_token"]
    )

    credentials = {
        "access_token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "token_type": tokens["token_type"],
        "scope": tokens["scope"],
        "expires_at": tokens["expires_at"]
    }

    return {
        "google_email": identity["google_email"],
        "google_subject": identity["google_subject"],
        "tokens": credentials
    }
