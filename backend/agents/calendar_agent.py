
from langchain_core.messages import AIMessage

from backend.workflows.state import AgentState


def calendar_node(state: AgentState):

    answer = (
        "Please use /calendar in Telegram "
        "to access your connected Google Calendar."
    )

    return {
        "messages": [
            AIMessage(content=answer)
        ],
        "response": answer,
        "sources": []
    }
