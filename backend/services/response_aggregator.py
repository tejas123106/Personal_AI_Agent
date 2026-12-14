
from backend.services.multi_agent_service import (
    collect_sources
)


AGENT_TITLES = {
    "chat": "General Information",
    "rag": "Document Analysis",
    "search": "Internet Search",
    "youtube": "YouTube Analysis",
    "gmail": "Email Summary",
    "calendar": "Calendar and Meetings"
}


def aggregate_responses(
    original_message: str,
    results: list
):

    if not results:

        return {
            "response": (
                "No agent results are available."
            ),
            "sources": [],
            "successful_tasks": 0,
            "failed_tasks": 0
        }

    sections = []

    successful_tasks = 0
    failed_tasks = 0

    for index, result in enumerate(
        results, start=1
    ):

        agent = result.get(
            "agent", "unknown"
        )

        title = AGENT_TITLES.get(
            agent,
            agent.capitalize()
        )

        response = str(
            result.get("response", "")
        ).strip()

        status = result.get(
            "status", "failed"
        )

        if status == "completed" and response:

            successful_tasks += 1

            sections.append(
                f"{index}. {title}\n\n"
                f"{response}"
            )

        else:

            failed_tasks += 1

            sections.append(
                f"{index}. {title}\n\n"
                "This task could not be completed.\n"
                f"{response}"
            )

    answer = "\n\n".join(sections)

    if failed_tasks:

        answer += (
            "\n\nSome tasks could not be completed. "
            "Please try those tasks again."
        )

    sources = collect_sources(results)

    return {
        "response": answer,
        "sources": sources,
        "successful_tasks": successful_tasks,
        "failed_tasks": failed_tasks
    }
