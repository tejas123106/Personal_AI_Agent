
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from backend.config import config


SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly"
]


def get_gmail_service(interactive=False):

    credentials = None

    credentials_path = Path(
        config.GMAIL_CREDENTIALS_PATH
    )

    token_path = Path(
        config.GMAIL_TOKEN_PATH
    )

    if token_path.exists():

        credentials = Credentials.from_authorized_user_file(
            str(token_path),
            SCOPES
        )

    if not credentials or not credentials.valid:

        if (
            credentials
            and credentials.expired
            and credentials.refresh_token
        ):

            credentials.refresh(Request())

        else:

            if not interactive:
                raise RuntimeError(
                    "Run gmail_auth.py to authorize Gmail first."
                )

            if not credentials_path.exists():

                raise FileNotFoundError(
                    "credentials.json not found."
                )

            flow = InstalledAppFlow.from_client_secrets_file(
                str(credentials_path),
                SCOPES
            )

            credentials = flow.run_local_server(
                port=0
            )

        token_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        token_path.write_text(
            credentials.to_json(),
            encoding="utf-8"
        )

    service = build(
        "gmail",
        "v1",
        credentials=credentials
    )

    return service


if __name__ == "__main__":

    service = get_gmail_service(interactive=True)

    profile = service.users().getProfile(
        userId="me"
    ).execute()

    print("Gmail authentication successful!")
    print("Connected email:", profile["emailAddress"])
    print("Total messages:", profile["messagesTotal"])
