
from langchain_ollama import OllamaEmbeddings

from backend.config import config


embeddings = OllamaEmbeddings(
    model=config.EMBEDDING_MODEL,
    base_url=config.OLLAMA_BASE_URL
)
