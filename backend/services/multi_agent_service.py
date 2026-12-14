
from langchain_core.messages import HumanMessage

from backend.agents.chat_agent import chat_node
from backend.agents.rag_agent import rag_node
from backend.agents.search_agent import search_node
from backend.agents.youtube_agent import youtube_node
from backend.agents.gmail_agent import gmail_node
from backend.agents.calendar_agent import calendar_node


AGENT_REGISTRY = {
    "chat": chat_node,
    "rag": rag_node,
    "search": search_node,
    "youtube": youtube_node,
    "gmail": gmail_node,
    "calendar": calendar_node
}


def prepare_task_message(agent, task):

    task = task.strip()

    # Restrict calendar and Gmail execution to
    # fixed read-only requests.

    if agent == "calendar":

        text = task.lower()

        if "tomorrow" in text:
            return "/calendar tomorrow"

        if "today" in text:
            return "/calendar today"

        if "week" in text:
            return "/calendar this week"

        if "month" in text:
            return "/calendar this month"

        return "/calendar upcoming events"

    if agent == "gmail":

        text = task.lower()

        if "unread" in text:
            return "/gmail unread emails"

        if "important" in text:
            return "/gmail important emails"

        return "/gmail latest emails"

    return task


def execute_agent_task(
    agent_name: str,
    task: str,
    state: dict
):

    agent_function = AGENT_REGISTRY.get(
        agent_name
    )

    if agent_function is None:

        return {
            "agent": agent_name,
            "task": task,
            "status": "failed",
            "response": "Agent not available.",
            "sources": []
        }

    try:

        task_message = prepare_task_message(
            agent_name,
            task
        )

        task_state = {
            "messages": [
                HumanMessage(
                    content=task_message
                )
            ],
            "thread_id": state["thread_id"],
            "intent": agent_name,
            "response": "",
            "sources": [],
            "video_id": state.get(
                "video_id", ""
            )
        }

        print(
            f"[Multi-Agent] Executing: {agent_name}"
        )

        result = agent_function(
            task_state
        )

        response = result.get(
            "response", ""
        )

        return {
            "agent": agent_name,
            "task": task,
            "executed_task": task_message,
            "status": "completed",
            "response": response,
            "sources": result.get(
                "sources", []
            ),
            "video_id": result.get(
                "video_id", ""
            )
        }

    except Exception as error:

        print(
            f"[Multi-Agent] {agent_name} error:",
            type(error).__name__
        )

        return {
            "agent": agent_name,
            "task": task,
            "status": "failed",
            "response": (
                f"The {agent_name} agent "
                "could not complete the task."
            ),
            "sources": []
        }


def execute_multiple_tasks(
    tasks: list,
    state: dict
):

    results = []

    for task in tasks[:3]:

        result = execute_agent_task(
            agent_name=task["agent"],
            task=task["task"],
            state=state
        )

        results.append(result)

    return results


def collect_sources(results: list):

    sources = []

    seen = set()

    for result in results:

        for source in result.get(
            "sources", []
        ):

            source_key = (
                source.get("url"),
                source.get("file"),
                source.get("page"),
                source.get("sheet"),
                source.get("timestamp")
            )

            if source_key in seen:
                continue

            seen.add(source_key)

            sources.append({
                **source,
                "agent": result["agent"]
            })

    return sources
