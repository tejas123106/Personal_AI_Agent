
import re

from datetime import datetime, timedelta

from backend.tools.user_calendar_tool import (
    TIMEZONE,
    get_user_today_events,
    get_user_tomorrow_events,
    get_user_week_events,
    get_user_month_events,
    get_user_upcoming_events,
    search_user_events,
    get_user_busy_slots
)


def format_datetime(value: str):

    if not value:
        return "Not specified"

    try:

        if len(value) == 10:

            return datetime.fromisoformat(
                value
            ).strftime("%d %b %Y") + " (All day)"

        dt = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

        return dt.astimezone(TIMEZONE).strftime(
            "%d %b %Y, %I:%M %p"
        )

    except (ValueError, TypeError):

        return value


def format_events(events: list):

    if not events:
        return "No matching calendar events found."

    response = [
        f"Found {len(events)} calendar event(s):\n"
    ]

    for index, event in enumerate(events, 1):

        details = (
            f"{index}. {event['title']}\n"
            f"Start: {format_datetime(event['start'])}\n"
            f"End: {format_datetime(event['end'])}\n"
        )

        if event.get("location"):

            details += (
                f"Location: {event['location']}\n"
            )

        if event.get("link"):

            details += (
                f"Link: {event['link']}\n"
            )

        response.append(details)

    return "\n".join(response)


def find_user_free_slots(
    telegram_user_id: int,
    day_offset: int = 0,
    start_hour: int = 9,
    end_hour: int = 18,
    minimum_minutes: int = 30
):

    day = datetime.now(TIMEZONE) + timedelta(
        days=day_offset
    )

    start = day.replace(
        hour=start_hour,
        minute=0,
        second=0,
        microsecond=0
    )

    end = day.replace(
        hour=end_hour,
        minute=0,
        second=0,
        microsecond=0
    )

    start = max(
        start,
        datetime.now(TIMEZONE)
    )

    if start >= end:
        return []

    busy_slots = get_user_busy_slots(
        telegram_user_id,
        start,
        end
    )

    intervals = []

    for slot in busy_slots:

        busy_start = datetime.fromisoformat(
            slot["start"].replace("Z", "+00:00")
        ).astimezone(TIMEZONE)

        busy_end = datetime.fromisoformat(
            slot["end"].replace("Z", "+00:00")
        ).astimezone(TIMEZONE)

        intervals.append((
            max(start, busy_start),
            min(end, busy_end)
        ))

    intervals.sort()

    free_slots = []

    current = start

    minimum_duration = timedelta(
        minutes=minimum_minutes
    )

    for busy_start, busy_end in intervals:

        if busy_end <= busy_start:
            continue

        if busy_start - current >= minimum_duration:

            free_slots.append({
                "start": current,
                "end": busy_start
            })

        current = max(current, busy_end)

    if end - current >= minimum_duration:

        free_slots.append({
            "start": current,
            "end": end
        })

    return free_slots


def format_free_slots(slots: list):

    if not slots:

        return (
            "No available free slots found "
            "within the selected working hours."
        )

    response = [
        "Available free time slots:\n"
    ]

    for index, slot in enumerate(slots, 1):

        duration = int(
            (
                slot["end"] - slot["start"]
            ).total_seconds() / 60
        )

        response.append(
            f"{index}. "
            f"{slot['start'].strftime('%I:%M %p')} - "
            f"{slot['end'].strftime('%I:%M %p')}\n"
            f"Duration: {duration} minutes\n"
        )

    return "\n".join(response)


def process_calendar_request(
    telegram_user_id: int,
    message: str
):

    message = re.sub(
        r"^/calendar(?:@\w+)?\s*",
        "",
        message.strip(),
        flags=re.IGNORECASE
    )

    text = message.lower()

    if re.search(
        r"\b(create|add|delete|cancel|reschedule|"
        r"modify|update|book|remove)\b",
        text
    ):

        return (
            "Google Calendar is currently in "
            "read-only mode. Event creation, "
            "modification and deletion are not supported."
        )

    if text.startswith("search "):

        events = search_user_events(
            telegram_user_id,
            message[7:].strip()
        )

    elif "free" in text or "available" in text:

        day_offset = (
            1 if "tomorrow" in text else 0
        )

        slots = find_user_free_slots(
            telegram_user_id,
            day_offset=day_offset
        )

        return format_free_slots(slots)

    elif "tomorrow" in text:

        events = get_user_tomorrow_events(
            telegram_user_id
        )

    elif "today" in text:

        events = get_user_today_events(
            telegram_user_id
        )

    elif text in ("week", "this week"):

        events = get_user_week_events(
            telegram_user_id
        )

    elif text in ("month", "this month"):

        events = get_user_month_events(
            telegram_user_id
        )

    elif not text or "upcoming" in text or re.search(
        r"\bnext\s+\d+\s+days?\b",
        text
    ):

        match = re.search(
            r"\b(\d+)\s+days?\b",
            text
        )

        days = int(match.group(1)) if match else 7

        events = get_user_upcoming_events(
            telegram_user_id,
            days=days
        )

    else:

        return (
            "Supported Calendar requests:\n\n"
            "/calendar today\n"
            "/calendar tomorrow\n"
            "/calendar this week\n"
            "/calendar this month\n"
            "/calendar upcoming\n"
            "/calendar next 30 days\n"
            "/calendar search <keyword>\n"
            "/calendar free today\n"
            "/calendar free tomorrow"
        )

    return format_events(events)
