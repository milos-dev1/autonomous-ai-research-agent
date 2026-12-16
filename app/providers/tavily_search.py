"""Asynchronous adapter for the Tavily search API."""

from dataclasses import dataclass

import httpx

from app.config import get_settings


@dataclass(frozen=True)
class SearchResult:
    """A normalized web search result."""

    title: str
    url: str
    content: str
    score: float | None = None


class TavilySearchClient:
    """Search the public web through Tavily's HTTP API."""

    endpoint = "https://api.tavily.com/search"

    def __init__(self, api_key: str | None = None) -> None:
        settings = get_settings()
        self.api_key = api_key or settings.tavily_api_key
        if not self.api_key:
            raise ValueError("TAVILY_API_KEY is not configured")
        self.search_depth = settings.tavily_search_depth
        self.max_results = settings.tavily_max_results

    async def search(self, query: str, max_results: int | None = None) -> list[SearchResult]:
        """Search for relevant pages and normalize returned source metadata."""
        if not query.strip():
            raise ValueError("Search query must not be empty")

        payload = {
            "api_key": self.api_key,
            "query": query,
            "search_depth": self.search_depth,
            "max_results": max(1, min(max_results or self.max_results, 10)),
            "include_answer": False,
        }
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(self.endpoint, json=payload)
            response.raise_for_status()
            data = response.json()

        results: list[SearchResult] = []
        for item in data.get("results", []):
            url = item.get("url")
            if not url:
                continue
            results.append(
                SearchResult(
                    title=item.get("title") or url,
                    url=url,
                    content=item.get("content") or "",
                    score=item.get("score"),
                )
            )
        return results
