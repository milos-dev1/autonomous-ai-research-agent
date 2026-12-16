"""Unit tests for external provider adapters."""

import pytest

from app.providers.tavily_search import SearchResult, TavilySearchClient
from app.providers.webpage import WebpageExtractor


def test_search_result_normalizes_expected_fields() -> None:
    result = SearchResult(
        title="Example",
        url="https://example.com",
        content="Relevant page text",
        score=0.91,
    )

    assert result.title == "Example"
    assert result.url == "https://example.com"
    assert result.score == 0.91


@pytest.mark.asyncio
async def test_tavily_rejects_empty_query() -> None:
    client = TavilySearchClient(api_key="test-key")

    with pytest.raises(ValueError, match="must not be empty"):
        await client.search("   ")


@pytest.mark.asyncio
@pytest.mark.parametrize("url", ["", "file:///etc/passwd", "ftp://example.com"])
async def test_webpage_extractor_rejects_unsupported_urls(url: str) -> None:
    extractor = WebpageExtractor()

    with pytest.raises(ValueError, match="HTTP"):
        await extractor.extract(url)
