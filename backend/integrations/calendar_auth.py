
from pathlib import Path

from google.auth.transport.requests import Request
from google.auth.exceptions import RefreshError
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from backend.config import config


SCOPES = [
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/calendar.events"
]


def get_calendar_service(interactive=False):

    credentials = None

    credentials_path = Path(
        config.CALENDAR_CREDENTIALS_PATH
    )

    token_path = Path(
        config.CALENDAR_TOKEN_PATH
    )

    if token_path.exists():

        credentials = Credentials.from_authorized_user_file(
            str(token_path),
            SCOPES
        )

    if not credentials or not credentials.valid:

        if credentials and credentials.refresh_token:

            try:
                credentials.refresh(Request())

            except RefreshError:
                credentials = None

        if not credentials or not credentials.valid:

            if not interactive:

                raise RuntimeError(
                    "Google Calendar authorization required. "
                    "Run calendar_auth.py first."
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
        "calendar",
        "v3",
        credentials=credentials
    )

    return service


if __name__ == "__main__":

    service = get_calendar_service(
        interactive=True
    )

    calendar = service.calendars().get(
        calendarId=config.CALENDAR_ID
    ).execute()

    print("Google Calendar authentication successful!")

    print(
        "Calendar:",
        calendar.get("summary", "Primary Calendar")
    )

    print(
        "Timezone:",
        calendar.get("timeZone", "Unknown")
    )
