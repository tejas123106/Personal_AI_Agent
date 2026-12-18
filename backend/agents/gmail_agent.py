
from langchain_core.messages import AIMessage

from backend.workflows.state import AgentState


def gmail_node(state: AgentState):

    answer = (
        "Please use /gmail in Telegram "
        "to access your connected Google account."
    )

    return {
        "messages": [
            AIMessage(content=answer)
        ],
        "response": answer,
        "sources": []
    }
