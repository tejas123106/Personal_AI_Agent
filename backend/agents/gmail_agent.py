
import re

from langchain_core.messages import AIMessage

from backend.workflows.state import AgentState

from backend.tools.gmail_tool import (
    get_latest_emails,
    get_unread_emails,
    get_important_emails,
    search_emails
)

from backend.services.gmail_service import (
    format_emails,
    summarize_emails
)


def gmail_node(state: AgentState):

    question = state["messages"][-1].content

    clean_question = question.strip()

    if clean_question.lower().startswith("/gmail"):
        clean_question = clean_question[6:].strip()

    message = clean_question.lower()

    count_match = re.search(
        r"\b(\d+)\s+(?:latest\s+|recent\s+|"
        r"unread\s+|important\s+)?emails?\b",
        message
    )

    if not count_match:

        count_match = re.search(
            r"(?:latest|recent|unread|important)"
            r"\s+(\d+)",
            message
        )

    count = (
        int(count_match.group(1))
        if count_match else 5
    )

    count = max(1, min(count, 20))

    try:

        if re.search(
            r"\b(send|delete|forward|reply|draft|"
            r"archive|modify)\b",
            message
        ):

            answer = (
                "Gmail is currently in read-only mode. "
                "Email sending, drafting and modification "
                "will be implemented in the next phase."
            )

        else:

            if message.startswith("search "):

                query = clean_question[7:].strip()

                emails = search_emails(
                    query=query,
                    max_results=count
                )

            elif "unread" in message:

                emails = get_unread_emails(count)

            elif "important" in message:

                emails = get_important_emails(count)

            elif "today" in message:

                emails = search_emails(
                    query="in:inbox newer_than:1d",
                    max_results=count
                )

            elif "this week" in message:

                emails = search_emails(
                    query="in:inbox newer_than:7d",
                    max_results=count
                )

            elif "related to" in message:

                index = message.index("related to")

                keyword = clean_question[
                    index + len("related to"):
                ].strip().strip("?")

                emails = search_emails(
                    query=keyword,
                    max_results=count
                )

            elif "from " in message:

                index = message.index("from ")

                sender = clean_question[
                    index + 5:
                ].strip().strip("?")

                emails = search_emails(
                    query=f"from:({sender})",
                    max_results=count
                )

            else:

                emails = get_latest_emails(count)

            summary_keywords = [
                "summarize",
                "summarise",
                "summary",
                "analyze",
                "analyse",
                "explain",
                "deadline"
            ]

            if any(
                word in message
                for word in summary_keywords
            ):

                answer = summarize_emails(
                    emails,
                    question
                )

            else:

                answer = format_emails(emails)

    except Exception as error:

        print(
            "Gmail agent error:",
            type(error).__name__
        )

        answer = (
            "Unable to access Gmail. "
            "Please check your Gmail authorization "
            "and backend terminal."
        )

    return {
        "messages": [
            AIMessage(content=answer)
        ],
        "response": answer,
        "sources": []
    }
