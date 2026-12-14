
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage

from backend.config import config


llm = ChatOllama(
    model=config.OLLAMA_MODEL,
    base_url=config.OLLAMA_BASE_URL,
    temperature=0.2,
    num_ctx=4096
)


def generate_response(message: str) -> str:

    response = llm.invoke([
        SystemMessage(
            content="You are a helpful personal AI assistant."
        ),
        HumanMessage(content=message)
    ])

    return response.content
