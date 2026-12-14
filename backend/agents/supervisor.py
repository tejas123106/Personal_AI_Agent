
from backend.workflows.state import AgentState

from backend.tools.youtube_tool import (
    extract_video_id
)

from backend.services.intent_service import (
    classify_intent
)

from backend.services.task_planner import (
    create_task_plan,
    requires_multiple_agents
)


VALID_INTENTS = {
    "chat",
    "rag",
    "search",
    "youtube",
    "gmail",
    "calendar"
    "memory"
}


COMMAND_ROUTES = {
    "/chat": "chat",
    "/rag": "rag",
    "/search": "search",
    "/youtube": "youtube",
    "/gmail": "gmail",
    "/calendar": "calendar",
    "/confirm": "calendar",
    "/cancel": "calendar",
    "/remember": "memory",
    "/memories": "memory",
    "/forget": "memory",
    "/forget_all": "memory"
}


def keyword_routing(message: str):

    message = message.lower().strip()

    gmail_keywords = [
        "my gmail",
        "my email",
        "my inbox",
        "latest email",
        "recent email",
        "unread email",
        "important email",
        "show emails",
        "find emails",
        "read emails",
        "check emails",
        "summarize emails",
        "emails from",
        "emails related to",
        "send email",
        "reply to email"
    ]

    calendar_keywords = [
        "my calendar",
        "google calendar",
        "my schedule",
        "my meetings",
        "my meeting",
        "my appointments",
        "my events",
        "today's schedule",
        "tomorrow's schedule",
        "upcoming events",
        "upcoming meetings",
        "events today",
        "events tomorrow",
        "events this week",
        "free slots",
        "free time",
        "am i free",
        "check availability",
        "schedule a meeting",
        "schedule my",
        "schedule an",
        "schedule meeting",
        "create an event",
        "create event",
        "add an event",
        "add event",
        "book a meeting",
        "cancel meeting",
        "reschedule",
        "delete event",
        "update event"
    ]

    document_keywords = [
        "uploaded document",
        "uploaded file",
        "this pdf",
        "this document",
        "this file",
        "from the pdf",
        "from the document",
        "from my document",
        "summarize the document",
        "according to the document",
        "uploaded spreadsheet"
    ]

    search_keywords = [
        "latest",
        "current news",
        "recent updates",
        "recent news",
        "search internet",
        "search the web",
        "search online",
        "breaking news",
        "real time",
        "real-time",
        "weather",
        "live score",
        "stock price"
    ]

    if any(
        word in message
        for word in gmail_keywords
    ):
        return "gmail"

    if any(
        word in message
        for word in calendar_keywords
    ):
        return "calendar"

    if any(
        word in message
        for word in document_keywords
    ):
        return "rag"

    if any(
        word in message
        for word in search_keywords
    ):
        return "search"

    return "chat"


def get_conversation_history(state: AgentState):

    messages = state.get("messages", [])

    previous_messages = messages[:-1][-6:]

    history = []

    for message in previous_messages:

        role = message.type

        content = str(message.content)[:500]

        history.append(
            f"{role}: {content}"
        )

    return "\n".join(history)


def plan_multiple_tasks(message: str):

    tasks = create_task_plan(message)

    if not requires_multiple_agents(tasks):
        return []

    allowed_agents = {
        "chat",
        "rag",
        "search",
        "youtube",
        "gmail",
        "calendar"
    }

    if any(
        task["agent"] not in allowed_agents
        for task in tasks
    ):
        return []

    # Do not mix external web requests with
    # private-data agents in the initial version.

    agents = {
        task["agent"]
        for task in tasks
    }

    private_agents = {
        "gmail",
        "calendar",
        "rag"
    }

    external_agents = {
        "search",
        "youtube"
    }

    if (
        agents.intersection(private_agents)
        and agents.intersection(external_agents)
    ):
        return []

    return tasks[:3]



def supervisor_node(state: AgentState):

    original_message = str(
        state["messages"][-1].content
    ).strip()

    message = original_message.lower()

    intent = None

    routing_method = None

    # LEVEL 1: Explicit command routing

    parts = message.split(maxsplit=1)

    command = parts[0] if parts else ""

    command = command.split("@")[0]


    if command == "/multi":

        request = original_message.split(
            maxsplit=1
        )

        tasks = []

        if len(request) == 2:

            tasks = plan_multiple_tasks(
                request[1]
            )

        return {
            "intent": "multi",
            "tasks": tasks,
            "sources": []
        }


    if command in COMMAND_ROUTES:

        intent = COMMAND_ROUTES[command]

        routing_method = "command"

    elif message.startswith(
        ("remember that ", "remember this:")
):
        intent = "memory"
        routing_method = "memory_request"

    # LEVEL 2: YouTube URL detection

    elif extract_video_id(original_message):

        intent = "youtube"

        routing_method = "youtube_url"

    # LEVEL 3: YouTube conversation context

    elif state.get("video_id") and any(
        phrase in message
        for phrase in [
            "this video",
            "the video",
            "in the video",
            "from the video",
            "video summary",
            "video transcript"
        ]
    ):

        intent = "youtube"

        routing_method = "video_context"

    # LEVEL 4: Intelligent LLM routing

    else:

        history = get_conversation_history(
            state
        )

        intent = classify_intent(
            message=original_message,
            history=history
        )

        if intent in VALID_INTENTS:

            routing_method = "llm"

        # LEVEL 5: Keyword fallback

        else:

            intent = keyword_routing(
                original_message
            )

            routing_method = "keyword_fallback"

    # Final validation

    if intent not in VALID_INTENTS:

        intent = "chat"

        routing_method = "default"

    print(
        f"[Supervisor] "
        f"Agent: {intent} | "
        f"Method: {routing_method}"
    )

    return {
    "intent": intent,
    "sources": [],
    "tasks": []
}
