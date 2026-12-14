
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from backend.config import config

from backend.integrations.calendar_auth import (
    get_calendar_service
)


TIMEZONE = ZoneInfo(config.CALENDAR_TIMEZONE)


def get_events(start_time, end_time, query=None,
               max_results=100):

    service = get_calendar_service()

    parameters = {
        "calendarId": config.CALENDAR_ID,
        "timeMin": start_time.isoformat(),
        "timeMax": end_time.isoformat(),
        "singleEvents": True,
        "orderBy": "startTime",
        "timeZone": config.CALENDAR_TIMEZONE,
        "maxResults": min(max_results, 250)
    }

    if query:
        parameters["q"] = query

    events = []

    while True:

        response = service.events().list(
            **parameters
        ).execute()

        for event in response.get("items", []):

            if event.get("status") == "cancelled":
                continue

            events.append({
                "id": event.get("id"),
                "title": event.get(
                    "summary", "Untitled Event"
                ),
                "start": event.get("start", {}).get(
                    "dateTime",
                    event.get("start", {}).get("date")
                ),
                "end": event.get("end", {}).get(
                    "dateTime",
                    event.get("end", {}).get("date")
                ),
                "location": event.get("location", ""),
                "description": event.get(
                    "description", ""
                ),
                "link": event.get("htmlLink", ""),
                "status": event.get("status", ""),
                "transparency": event.get(
                    "transparency", "opaque"
                )
            })

        if len(events) >= max_results:
            break

        next_page = response.get("nextPageToken")

        if not next_page:
            break

        parameters["pageToken"] = next_page

    return events[:max_results]


def get_today_events():

    now = datetime.now(TIMEZONE)

    start = now.replace(
        hour=0, minute=0,
        second=0, microsecond=0
    )

    end = start + timedelta(days=1)

    return get_events(start, end)


def get_tomorrow_events():

    tomorrow = datetime.now(TIMEZONE) + timedelta(
        days=1
    )

    start = tomorrow.replace(
        hour=0, minute=0,
        second=0, microsecond=0
    )

    end = start + timedelta(days=1)

    return get_events(start, end)


def get_week_events():

    now = datetime.now(TIMEZONE)

    start = (
        now - timedelta(days=now.weekday())
    ).replace(
        hour=0, minute=0,
        second=0, microsecond=0
    )

    end = start + timedelta(days=7)

    return get_events(start, end)


def get_month_events():

    now = datetime.now(TIMEZONE)

    start = now.replace(
        day=1, hour=0, minute=0,
        second=0, microsecond=0
    )

    end = (
        start.replace(day=28) + timedelta(days=4)
    ).replace(day=1)

    return get_events(start, end)


def get_upcoming_events(days=7):

    start = datetime.now(TIMEZONE)

    end = start + timedelta(days=days)

    return get_events(start, end)


def search_events(keyword, days=90):

    start = datetime.now(TIMEZONE)

    end = start + timedelta(days=days)

    return get_events(
        start,
        end,
        query=keyword
    )


def get_busy_slots(start_time, end_time):

    service = get_calendar_service()

    body = {
        "timeMin": start_time.isoformat(),
        "timeMax": end_time.isoformat(),
        "timeZone": config.CALENDAR_TIMEZONE,
        "items": [
            {"id": config.CALENDAR_ID}
        ]
    }

    response = service.freebusy().query(
        body=body
    ).execute()

    calendar = response["calendars"][
        config.CALENDAR_ID
    ]

    if calendar.get("errors"):
        raise RuntimeError(
            "Unable to check calendar availability."
        )

    return calendar.get("busy", [])


def create_calendar_event(
    title,
    start_time,
    end_time,
    timezone,
    event_id
):

    service = get_calendar_service()

    event_body = {
        "id": event_id,
        "summary": title,
        "start": {
            "dateTime": start_time,
            "timeZone": timezone
        },
        "end": {
            "dateTime": end_time,
            "timeZone": timezone
        }
    }

    event = service.events().insert(
        calendarId=config.CALENDAR_ID,
        body=event_body,
        sendUpdates="none"
    ).execute()

    return {
        "id": event.get("id"),
        "title": event.get("summary"),
        "start": event.get("start"),
        "end": event.get("end"),
        "link": event.get("htmlLink")
    }
