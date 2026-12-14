
from datetime import datetime
from uuid import uuid4

from backend.services.datetime_service import (
    extract_event_details
)

from backend.tools.calendar_tool import (
    get_busy_slots
)

from backend.database.pending_actions import (
    save_pending_action
)


def prepare_calendar_event(message, thread_id):

    try:

        event = extract_event_details(message)

    except ValueError as error:

        return str(error)

    start = datetime.fromisoformat(event["start"])

    end = datetime.fromisoformat(event["end"])

    # Check scheduling conflicts

    busy_slots = get_busy_slots(start, end)

    if busy_slots:

        return (
            "You already have a busy time slot "
            "during this period.\n"
            "Please choose another time."
        )

    # Generate unique event ID

    event["event_id"] = uuid4().hex

    # Store pending action in SQLite

    code = save_pending_action(
        thread_id=thread_id,
        action="create_event",
        payload=event
    )

    # Request user confirmation

    return (
        "Confirm new Calendar event\n\n"
        f"Title: {event['title']}\n"
        f"Date: {start.strftime('%d %B %Y')}\n"
        f"Start: {start.strftime('%I:%M %p')}\n"
        f"End: {end.strftime('%I:%M %p')}\n"
        f"Duration: {event['duration_minutes']} minutes\n"
        f"Timezone: {event['timezone']}\n\n"
        "No scheduling conflicts found "
        "on your primary calendar.\n\n"
        f"Reply /confirm {code} to create the event.\n"
        "Reply /cancel to cancel.\n\n"
        "Confirmation expires in 10 minutes."
    )
