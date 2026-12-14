
from tavily import TavilyClient

from backend.config import config


def search_web(query: str, max_results: int = 5):

    if not config.TAVILY_API_KEY:

        raise ValueError(
            "Tavily API key is missing."
        )

    client = TavilyClient(
        api_key=config.TAVILY_API_KEY
    )

    response = client.search(
        query=query,
        search_depth="basic",
        max_results=max_results,
        include_answer=False,
        include_raw_content=False
    )

    results = []

    for item in response.get("results", []):

        results.append({
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "content": item.get("content", ""),
            "score": item.get("score", 0)
        })

    return results
