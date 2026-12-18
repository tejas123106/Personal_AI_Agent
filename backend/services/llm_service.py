
from langchain_ollama import ChatOllama
from langchain_groq import ChatGroq

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from backend.config import config


def get_llm(
    temperature: float = 0.2,
    max_tokens: int = 2048
):

    provider = config.LLM_PROVIDER.lower().strip()

    if provider == "groq":

        if not config.GROQ_API_KEY:
            raise ValueError(
                "GROQ_API_KEY is not configured."
            )

        return ChatGroq(
            model=config.GROQ_MODEL,
            api_key=config.GROQ_API_KEY,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=config.LLM_REQUEST_TIMEOUT,
            max_retries=0
        )

    elif provider == "ollama":

        return ChatOllama(
            model=config.OLLAMA_MODEL,
            base_url=config.OLLAMA_BASE_URL,
            temperature=temperature,
            num_ctx=4096,
            num_predict=max_tokens,
            client_kwargs={
                "timeout": config.LLM_REQUEST_TIMEOUT
            }
        )

    else:

        raise ValueError(
            f"Unsupported LLM provider: {provider}"
        )


llm = get_llm()


def generate_response(message: str) -> str:

    response = llm.invoke([
        SystemMessage(
            content=(
                "You are a helpful personal AI assistant."
            )
        ),
        HumanMessage(content=message)
    ])

    return response.content
