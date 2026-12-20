
from html import escape
from backend.config import config

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from backend.services.oauth_session_service import (
    consume_oauth_session
)

from backend.services.google_oauth_service import (
    complete_google_authorization
)

from backend.services.pending_google_service import (
    save_pending_google_connection
)


router = APIRouter(
    prefix="/auth/google",
    tags=["Google Authentication"]
)


def html_response(
    title: str,
    message: str,
    status_code: int = 200
):

    content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport"
              content="width=device-width, initial-scale=1">
        <title>{escape(title)}</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                background: #f4f6f8;
                padding: 30px;
            }}

            .container {{
                max-width: 500px;
                margin: 60px auto;
                padding: 30px;
                background: white;
                border-radius: 12px;
                text-align: center;
                overflow-wrap: anywhere;
            }}

            h2 {{
                color: #1a73e8;
            }}

            p {{
                line-height: 1.7;
                white-space: pre-wrap;
            }}
        </style>
    </head>

    <body>
        <div class="container">
            <h2>{escape(title)}</h2>
            <p>{escape(message)}</p>
        </div>
    </body>
    </html>
    """

    return HTMLResponse(
        content=content,
        status_code=status_code,
        headers={
            "Cache-Control": "no-store",
            "Referrer-Policy": "no-referrer",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": (
                "default-src 'none'; "
                "style-src 'unsafe-inline'; "
                "frame-ancestors 'none'; "
                "base-uri 'none'"
            )
        }
    )



@router.get("/callback", response_class=HTMLResponse)
def google_callback(
    code: str = "",
    state: str = "",
    error: str = ""
):

    # Public Google access restriction
    if config.PUBLIC_MODE and not config.PUBLIC_GOOGLE_ENABLED:

        return html_response(
            "Google Integration Unavailable",
            "Google account connection is currently "
            "unavailable in public mode.",
            403
        )

    if not state:

        return html_response(
            "Invalid Login Request",
            "Return to Telegram and request a new login link.",
            400
        )

    try:

        session = consume_oauth_session(state)

        if session is None:

            return html_response(
                "Login Session Expired",
                "Return to Telegram and request a new login link.",
                400
            )

        if error or not code:

            return html_response(
                "Authorization Cancelled",
                "Google authorization was not completed.",
                400
            )

        result = complete_google_authorization(
            code=code,
            code_verifier=session["code_verifier"]
        )

        confirmation_code = save_pending_google_connection(
            telegram_user_id=session["telegram_user_id"],
            google_email=result["google_email"],
            google_subject=result["google_subject"],
            tokens=result["tokens"],
            expected_user_id=session["user_id"],
            google_auth_generation=session["google_auth_generation"]
        )
        return html_response(
            "Google Authorization Successful",
            (
                f"Google account: {result['google_email']}\n\n"
                "Your account is not connected yet.\n\n"
                "Return to your original Telegram chatbot "
                "conversation and confirm the connection using:\n\n"
                f"/confirm_google {confirmation_code}\n\n"
                "This confirmation code expires in 10 minutes."
            )
        )

    except Exception as error:

        print("Google OAuth callback error:")
        print("Error type:", type(error).__name__)

        return html_response(
            "Authentication Failed",
            "Return to Telegram and request a new login link.",
            400
        )
