from langchain_groq import ChatGroq
from backend.config import config

llm = ChatGroq(
    model=config.GROQ_MODEL,
    api_key=config.GROQ_API_KEY,
    temperature=0.2,
    max_tokens=1024
)

response = llm.invoke(
    "Explain artificial intelligence in five lines."
)

print("Model:", config.GROQ_MODEL)
print("\nAI Response:")
print(response.content)