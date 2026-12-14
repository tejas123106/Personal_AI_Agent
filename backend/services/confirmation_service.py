
from datetime import datetime

from backend.database.pending_actions import (
    consume_pending_action,
    cancel_pending_action
)

from backend.tools.calendar_tool import (
    create_calendar_event,
    get_busy_slots
)


def confirm_action(thread_id, code):

    pending = consume_pending_action(
        thread_id,
        code
    )

    if not pending:

        return (
            "No valid pending action found. "
            "The confirmation may have expired."
        )

    if pending["action"] != "create_event":

        return "Unsupported action."

    event = pending["payload"]

    start = datetime.fromisoformat(event["start"])
    end = datetime.fromisoformat(event["end"])

    if start <= datetime.now(start.tzinfo):

        return (
            "The requested start time has passed. "
            "Please schedule the event again."
        )

    try:

        if get_busy_slots(start, end):

            return (
                "A scheduling conflict has appeared. "
                "The event was not created."
            )

        result = create_calendar_event(
            title=event["title"],
            start_time=event["start"],
            end_time=event["end"],
            timezone=event["timezone"],
            event_id=event["event_id"]
        )

        return (
            "Event created successfully!\n\n"
            f"Title: {result['title']}\n"
            f"Date: {start.strftime('%d %B %Y')}\n"
            f"Start: {start.strftime('%I:%M %p')}\n"
            f"End: {end.strftime('%I:%M %p')}\n\n"
            f"Google Calendar: {result['link']}"
        )

    except Exception as error:

        print(
            "Calendar confirmation error:",
            type(error).__name__
        )

        return (
            "Unable to verify event creation. "
            "Check Google Calendar before retrying."
        )


def cancel_action(thread_id):

    cancelled = cancel_pending_action(thread_id)

    if cancelled:

        return (
            "Pending action cancelled. "
            "No Calendar changes were made."
        )

    return "No pending action to cancel."
