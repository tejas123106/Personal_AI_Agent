
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import AIMessage
from backend.agents.rag_agent import rag_node
from backend.agents.cloud_rag_agent import (
    cloud_rag_node
)

from backend.config import config

from backend.workflows.state import AgentState
from backend.workflows.routing import route_agent

from backend.agents.supervisor import supervisor_node
from backend.agents.chat_agent import chat_node
from backend.agents.rag_agent import rag_node
from backend.agents.search_agent import search_node
from backend.agents.youtube_agent import youtube_node
from backend.agents.gmail_agent import gmail_node
from backend.agents.calendar_agent import calendar_node

from backend.database.memory import memory
from backend.agents.memory_agent import memory_node
from backend.agents.multi_agent import multi_agent_node

def selected_rag_node(state):

    if config.RAG_PROVIDER == "cloud":

        return cloud_rag_node(state)

    return rag_node(state)


def unavailable_node(state: AgentState):

    intent = state["intent"]

    answer = f"The {intent} agent is not implemented yet."

    return {
        "messages": [AIMessage(content=answer)],
        "response": answer,
        "sources": []
    }


builder = StateGraph(AgentState)


# Register all agent nodes

builder.add_node("supervisor", supervisor_node)
builder.add_node("chat", chat_node)
builder.add_node("rag", selected_rag_node)
builder.add_node("search", search_node)
builder.add_node("youtube", youtube_node)
builder.add_node("gmail", gmail_node)
builder.add_node("calendar", calendar_node)
builder.add_node("memory", memory_node)
builder.add_node("multi", multi_agent_node)
builder.add_node("unavailable", unavailable_node)


# Start workflow

builder.add_edge(START, "supervisor")


# Conditional routing

builder.add_conditional_edges(
    "supervisor",
    route_agent,
    {
        "chat": "chat",
        "rag": "rag",
        "search": "search",
        "youtube": "youtube",
        "gmail": "gmail",
        "calendar": "calendar",
        "memory": "memory",
        "multi": "multi",
        "unavailable": "unavailable"
    }
)


# End workflow

builder.add_edge("chat", END)
builder.add_edge("rag", END)
builder.add_edge("search", END)
builder.add_edge("youtube", END)
builder.add_edge("gmail", END)
builder.add_edge("calendar", END)
builder.add_edge("memory", END)
builder.add_edge("multi", END)
builder.add_edge("unavailable", END)


# Compile graph with SQLite memory

agent_graph = builder.compile(
    checkpointer=memory
)
