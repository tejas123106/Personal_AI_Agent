
import re

from langchain_core.messages import AIMessage

from backend.workflows.state import AgentState

from backend.services.calendar_write_service import (
    prepare_calendar_event
)

from backend.services.confirmation_service import (
    confirm_action,
    cancel_action
)

from backend.tools.calendar_tool import (
    get_today_events,
    get_tomorrow_events,
    get_week_events,
    get_month_events,
    get_upcoming_events,
    search_events
)

from backend.services.calendar_service import (
    format_events,
    summarize_events,
    find_free_slots
)


def calendar_node(state: AgentState):

    question = state["messages"][-1].content

    clean_question = question.strip()

    if clean_question.lower().startswith("/calendar"):

        clean_question = clean_question[9:].strip()

    message = clean_question.lower()

    try:

        # Cancel pending action

        if message == "/cancel":

            answer = cancel_action(
                state["thread_id"]
            )

        # Confirm pending action

        elif message.split(maxsplit=1)[0:1] == ["/confirm"]:

            parts = clean_question.split()

            if len(parts) != 2:

                answer = (
                    "Please provide the confirmation code.\n"
                    "Example: /confirm a4b82c10"
                )

            else:

                answer = confirm_action(
                    state["thread_id"],
                    parts[1]
                )

        # Create a new Calendar event

        elif re.search(
            r"^(?:please\s+)?"
            r"(create|add|book|schedule)\b",
            message
        ):

            answer = prepare_calendar_event(
                clean_question,
                state["thread_id"]
            )

        # Future Calendar operations

        elif re.search(
            r"^(?:please\s+)?"
            r"(delete|cancel|reschedule|update|"
            r"remove|remind)\b",
            message
        ):

            answer = (
                "Event modification, deletion "
                "and reminders are not implemented yet."
            )

        # Check available time slots

        elif any(
            word in message for word in [
                "free slot",
                "available slot",
                "availability",
                "am i free",
                "free time"
            ]
        ):

            if re.search(
                r"\b\d{1,2}(?::\d{2})?\s*(am|pm)\b"
                r"|\b\d{1,2}:\d{2}\b",
                message
            ):

                answer = (
                    "Exact-time availability checks "
                    "are not implemented yet. "
                    "Ask for today's or tomorrow's "
                    "available slots."
                )

            elif "tomorrow" in message or "today" in message:

                day_offset = (
                    1 if "tomorrow" in message else 0
                )

                answer = find_free_slots(
                    day_offset=day_offset
                )

            else:

                answer = (
                    "Would you like to check available "
                    "time slots today or tomorrow?"
                )

        # Read Calendar events

        else:

            if message == "search" or message.startswith("search "):

                keyword = clean_question[6:].strip()

                if not keyword:

                    return {
                        "messages": [
                            AIMessage(
                                content="Enter an event name."
                            )
                        ],
                        "response": "Enter an event name.",
                        "sources": []
                    }

                events = search_events(keyword)

            elif "tomorrow" in message:

                events = get_tomorrow_events()

            elif "today" in message:

                events = get_today_events()

            elif "this week" in message:

                events = get_week_events()

            elif "this month" in message:

                events = get_month_events()

            elif "next 30 days" in message:

                events = get_upcoming_events(days=30)

            elif "next 7 days" in message:

                events = get_upcoming_events(days=7)

            elif "when is my " in message:

                keyword = clean_question[
                    message.index("when is my ") + 11:
                ].strip().strip("?")

                events = search_events(keyword)

            else:

                events = get_upcoming_events(days=7)

            # AI-based Calendar summary

            summary_keywords = [
                "summarize",
                "summarise",
                "summary",
                "briefing",
                "analyze",
                "analyse"
            ]

            if any(
                word in message
                for word in summary_keywords
            ):

                answer = summarize_events(
                    events,
                    question
                )

            else:

                answer = format_events(events)

    except Exception as error:

        print(
            "Calendar agent error:",
            type(error).__name__
        )

        answer = (
            "Unable to process the Calendar request. "
            "Please check Calendar authorization, "
            "Ollama and the backend terminal."
        )

    return {
        "messages": [
            AIMessage(content=answer)
        ],
        "response": answer,
        "sources": []
    }
