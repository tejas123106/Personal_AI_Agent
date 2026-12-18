
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from backend.config import config

from backend.services.google_api_service import (
    get_user_calendar_service
)

from backend.services.google_account_service import (
    get_google_account
)


user_id = int(config.TELEGRAM_ALLOWED_USER_ID)

account = get_google_account(user_id)

print("Connected account:", account["google_email"])

service = get_user_calendar_service(user_id)

timezone = ZoneInfo("Asia/Kolkata")

start = datetime.now(timezone).replace(
    hour=0,
    minute=0,
    second=0,
    microsecond=0
)

start = start - timedelta(days=7)

end = start + timedelta(days=30)

print("Start time:", start.isoformat())
print("End time:", end.isoformat())

print("\nAvailable calendars:\n")

page_token = None

while True:

    calendars = service.calendarList().list(
        pageToken=page_token
    ).execute()

    for calendar in calendars.get("items", []):

        calendar_id = calendar["id"]

        print("Calendar:", calendar.get("summary"))
        print("Primary:", calendar.get("primary", False))
        print("Timezone:", calendar.get("timeZone"))

        try:

            response = service.events().list(
                calendarId=calendar_id,
                timeMin=start.isoformat(),
                timeMax=end.isoformat(),
                singleEvents=True,
                orderBy="startTime",
                timeZone="Asia/Kolkata"
            ).execute()

            events = response.get("items", [])

            print("Total events on first page:", len(events))

            for event in events:

                print("Event:", event.get("summary"))
                print("Start:", event.get("start"))
                print("End:", event.get("end"))

        except Exception as error:

            print("Calendar error:", type(error).__name__)

        print("-" * 50)

    page_token = calendars.get("nextPageToken")

    if not page_token:
        break
