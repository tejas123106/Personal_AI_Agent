
from langchain_core.messages import AIMessage

from backend.workflows.state import AgentState

from backend.services.cloud_rag_service import (
    answer_document_question
)


def cloud_rag_node(state: AgentState):

    telegram_user_id = state.get(
        "telegram_user_id"
    )

    if (
        not isinstance(telegram_user_id, int)
        or telegram_user_id <= 0
    ):

        answer = (
            "Please access your cloud documents "
            "through your authenticated "
            "Telegram account."
        )

        return {
            "messages": [
                AIMessage(content=answer)
            ],
            "response": answer,
            "sources": []
        }

    messages = state.get("messages", [])

    if not messages:

        return {
            "response": "Please enter a question.",
            "sources": []
        }

    question = messages[-1].content

    if not isinstance(question, str):

        return {
            "response": "Please enter a text question.",
            "sources": []
        }

    if question.startswith("/rag"):

        question = question[4:].strip()

    if not question:

        return {
            "response": (
                "Please provide a question "
                "about your documents."
            ),
            "sources": []
        }

    result = answer_document_question(
        telegram_user_id=telegram_user_id,
        question=question
    )

    answer = result["answer"]

    return {
        "messages": [
            AIMessage(content=answer)
        ],
        "response": answer,
        "sources": result["sources"]
    }
