
from typing import Annotated, TypedDict

from typing import NotRequired

from langchain_core.messages import BaseMessage

from langgraph.graph.message import add_messages


class AgentState(TypedDict):

    messages: Annotated[
        list[BaseMessage],
        add_messages
    ]

    intent: str

    response: str

    thread_id: str

    sources: list[dict]

    video_id: str

    conversation_summary: str

    summarized_message_count: int

    tasks: list[dict]

    telegram_user_id: NotRequired[int]
