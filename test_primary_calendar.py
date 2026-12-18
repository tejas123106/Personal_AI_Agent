
from backend.config import config

from backend.services.google_api_service import (
    get_user_calendar_service
)

user_id = int(config.TELEGRAM_ALLOWED_USER_ID)

service = get_user_calendar_service(user_id)

calendar = service.calendars().get(
    calendarId="primary"
).execute()

print("Primary calendar:", calendar.get("summary"))
print("Timezone:", calendar.get("timeZone"))

response = service.events().list(
    calendarId="primary",
    maxResults=50,
    singleEvents=True,
    timeMin="2026-12-01T00:00:00+05:30",
    timeMax="2027-01-01T00:00:00+05:30",
    orderBy="startTime"
).execute()

events = response.get("items", [])

print("\nTotal events:", len(events))

for event in events:

    print("\nTitle:", event.get("summary"))
    print("Start:", event.get("start"))
    print("End:", event.get("end"))
    print("Status:", event.get("status"))

if not events:
    print("No events found in the primary calendar.")
