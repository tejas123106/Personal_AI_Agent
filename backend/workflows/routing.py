
from backend.workflows.state import AgentState


def route_agent(state: AgentState):

    intent = state.get("intent", "chat")

    available_agents = {
        "chat",
        "rag",
        "search",
        "youtube",
        "gmail",
        "calendar",
        "memory",
        "multi"
    }

    if intent in available_agents:
        return intent

    return "unavailable"
