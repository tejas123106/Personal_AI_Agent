
import secrets

from fastapi import Header, HTTPException

from backend.config import config


def verify_backend_api_key(
    x_api_key: str | None = Header(default=None)
):

    expected_key = config.BACKEND_API_KEY

    if not expected_key:

        raise HTTPException(
            status_code=503,
            detail="API authentication is not configured."
        )

    if not x_api_key:

        raise HTTPException(
            status_code=401,
            detail="API key is required."
        )

    if not secrets.compare_digest(
        x_api_key.encode("utf-8"),
        expected_key.encode("utf-8")
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid API key."
        )

    return True


def restrict_legacy_api():

    if config.PUBLIC_MODE:

        raise HTTPException(
            status_code=403,
            detail=(
                "This endpoint is disabled in public mode. "
                "Please use the Telegram assistant."
            )
        )
