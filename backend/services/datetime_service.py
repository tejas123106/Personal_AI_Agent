
import json
import re
import dateparser

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from backend.config import config
from backend.services.llm_service import llm


TIMEZONE = ZoneInfo(config.CALENDAR_TIMEZONE)


def extract_event_details(message):

    now = datetime.now(TIMEZONE)

    system_prompt = """
    Extract calendar event details from the user's
    request.

    Return only a valid JSON object containing:

    {
        "title": "event title",
        "datetime_text": "original date and time phrase",
        "duration_minutes": 60
    }

    Rules:
    - Preserve the user's intended event title.
    - Preserve the original date and time phrase.
    - Do not invent missing dates or times.
    - If date or time is missing, use null.
    - Default duration is 60 minutes.
    - Convert hours into minutes.
    - Do not execute any action.
    - Return JSON only.
    """

    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=(
            f"Current date and time: {now.isoformat()}\n"
            f"User request: {message}"
        ))
    ])

    content = response.content.strip()

    content = re.sub(
        r"^```(?:json)?\s*",
        "",
        content
    )

    content = re.sub(
        r"\s*```$",
        "",
        content
    )

    try:

        details = json.loads(content)

    except (ValueError, TypeError):

        raise ValueError(
            "Unable to understand event details."
        )

    if not isinstance(details, dict):

        raise ValueError(
            "Invalid event information."
        )

    title = details.get("title")
    datetime_text = details.get("datetime_text")
    duration = details.get("duration_minutes", 60)

    if not isinstance(title, str) or not title.strip():

        raise ValueError(
            "Please provide an event title."
        )

    if not isinstance(datetime_text, str):

        raise ValueError(
            "Please provide an event date and time."
        )

    if not re.search(
        r"\b\d{1,2}(?::\d{2})?\s*(?:am|pm)\b"
        r"|\b\d{1,2}:\d{2}\b",
        datetime_text,
        re.IGNORECASE
    ):

        raise ValueError(
            "Please specify an exact time, "
            "such as 10 AM or 14:30."
        )

    try:

        duration = int(duration)

    except (ValueError, TypeError):

        raise ValueError(
            "Please provide a valid duration."
        )

    if not 1 <= duration <= 1440:

        raise ValueError(
            "Duration must be between "
            "1 minute and 24 hours."
        )

    start = dateparser.parse(
        datetime_text,
        settings={
            "TIMEZONE": config.CALENDAR_TIMEZONE,
            "RETURN_AS_TIMEZONE_AWARE": True,
            "PREFER_DATES_FROM": "future",
            "DATE_ORDER": "DMY",
            "RELATIVE_BASE": now
        }
    )

    if not start:

        raise ValueError(
            "Unable to understand the date and time."
        )

    start = start.astimezone(TIMEZONE)

    if start <= now:

        raise ValueError(
            "Please provide a future date and time."
        )

    end = start + timedelta(minutes=duration)

    return {
        "title": title.strip()[:200],
        "start": start.isoformat(),
        "end": end.isoformat(),
        "duration_minutes": duration,
        "timezone": config.CALENDAR_TIMEZONE
    }
