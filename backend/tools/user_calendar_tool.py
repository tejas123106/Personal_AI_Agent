
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from backend.config import config

from backend.services.google_api_service import (
    get_user_calendar_service
)


TIMEZONE = ZoneInfo(config.CALENDAR_TIMEZONE)


def get_user_events(
    telegram_user_id: int,
    start_time: datetime,
    end_time: datetime,
    query: str = "",
    max_results: int = 100
):

    service = get_user_calendar_service(
        telegram_user_id
    )

    events = []
    page_token = None

    max_results = max(1, min(max_results, 250))

    while len(events) < max_results:

        parameters = {
            "calendarId": "primary",
            "timeMin": start_time.isoformat(),
            "timeMax": end_time.isoformat(),
            "singleEvents": True,
            "orderBy": "startTime",
            "timeZone": str(TIMEZONE),
            "maxResults": min(
                100,
                max_results - len(events)
            )
        }

        if query:
            parameters["q"] = query

        if page_token:
            parameters["pageToken"] = page_token

        response = service.events().list(
            **parameters
        ).execute()

        for event in response.get("items", []):

            if event.get("status") == "cancelled":
                continue

            events.append({
                "id": event["id"],
                "title": event.get(
                    "summary", "Untitled event"
                ),
                "start": event["start"].get(
                    "dateTime",
                    event["start"].get("date")
                ),
                "end": event["end"].get(
                    "dateTime",
                    event["end"].get("date")
                ),
                "location": event.get("location", ""),
                "link": event.get("htmlLink", "")
            })

        page_token = response.get("nextPageToken")

        if not page_token:
            break

    return events[:max_results]


def get_user_today_events(telegram_user_id: int):

    start = datetime.now(TIMEZONE).replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )

    end = start + timedelta(days=1)

    return get_user_events(
        telegram_user_id,
        start,
        end
    )


def get_user_tomorrow_events(telegram_user_id: int):

    start = datetime.now(TIMEZONE).replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    ) + timedelta(days=1)

    end = start + timedelta(days=1)

    return get_user_events(
        telegram_user_id,
        start,
        end
    )


def get_user_week_events(telegram_user_id: int):

    today = datetime.now(TIMEZONE).replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )

    start = today - timedelta(
        days=today.weekday()
    )

    end = start + timedelta(days=7)

    return get_user_events(
        telegram_user_id,
        start,
        end
    )


def get_user_month_events(telegram_user_id: int):

    start = datetime.now(TIMEZONE).replace(
        day=1,
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )

    if start.month == 12:

        end = start.replace(
            year=start.year + 1,
            month=1
        )

    else:

        end = start.replace(
            month=start.month + 1
        )

    return get_user_events(
        telegram_user_id,
        start,
        end
    )


def get_user_upcoming_events(
    telegram_user_id: int,
    days: int = 7
):

    days = max(1, min(days, 90))

    start = datetime.now(TIMEZONE)

    end = start + timedelta(days=days)

    return get_user_events(
        telegram_user_id,
        start,
        end
    )


def search_user_events(
    telegram_user_id: int,
    keyword: str
):

    start = datetime.now(TIMEZONE)

    end = start + timedelta(days=90)

    return get_user_events(
        telegram_user_id,
        start,
        end,
        query=keyword
    )


def get_user_busy_slots(
    telegram_user_id: int,
    start_time: datetime,
    end_time: datetime
):

    service = get_user_calendar_service(
        telegram_user_id
    )

    response = service.freebusy().query(
        body={
            "timeMin": start_time.isoformat(),
            "timeMax": end_time.isoformat(),
            "timeZone": str(TIMEZONE),
            "items": [
                {"id": "primary"}
            ]
        }
    ).execute()

    calendar = response.get(
        "calendars", {}
    ).get("primary")

    if calendar is None or calendar.get("errors"):
        raise RuntimeError(
            "Unable to retrieve calendar availability."
        )

    return calendar.get("busy", [])
