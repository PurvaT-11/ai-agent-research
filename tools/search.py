from tavily import TavilyClient
from dotenv import load_dotenv
import os

def search_web(query: str, max_results: int = 5):

    load_dotenv()
    client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

    response = client.search(
        query=query,
        max_results=max_results
    )

    return [
        {
            "title": r["title"],
            "url": r["url"],
            "snippet": r["content"]
        }
        for r in response["results"]
    ]
