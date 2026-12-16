"""Unit tests for provider adapters and workflow boundaries."""

import asyncio
from types import SimpleNamespace

import pytest

from app.providers.nanogpt_client import NanoGPTClient
from app.providers.tavily_search import SearchResult, TavilySearchClient
from app.providers.webpage import WebpageExtractor


def test_search_result_normalizes_expected_fields() -> None:
    result = SearchResult(title="Example", url="https://example.com", content="Text", score=0.91)
    assert result.title == "Example"
    assert result.url == "https://example.com"
    assert result.score == 0.91


def test_nanogpt_requires_api_key(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.providers.nanogpt_client.get_settings",
        lambda: SimpleNamespace(nanogpt_api_key=None, nanogpt_model="test-model", nanogpt_base_url="https://api.nano-gpt.com/api/v1"),
    )
    with pytest.raises(ValueError, match="NANOGPT_API_KEY"):
        NanoGPTClient()


def test_nanogpt_requires_model(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.providers.nanogpt_client.get_settings",
        lambda: SimpleNamespace(nanogpt_api_key="test-key", nanogpt_model="", nanogpt_base_url="https://api.nano-gpt.com/api/v1"),
    )
    with pytest.raises(ValueError, match="NANOGPT_MODEL"):
        NanoGPTClient()


def test_tavily_rejects_empty_query() -> None:
    client = TavilySearchClient(api_key="test-key")
    with pytest.raises(ValueError, match="must not be empty"):
        asyncio.run(client.search("   "))


@pytest.mark.parametrize("url", [
    "", "file:///etc/passwd", "ftp://example.com",
    "http://127.0.0.1/private", "http://localhost/admin",
    "http://192.168.1.10/", "http://169.254.169.254/latest/meta-data/",
])
def test_webpage_extractor_rejects_unsafe_urls(url: str) -> None:
    with pytest.raises(ValueError):
        WebpageExtractor()._validate_url(url)


def test_report_citations_must_reference_retrieved_sources() -> None:
    from app.research.graph import validate_citations

    report = "Claim [S1]. Another claim [S2]. Unsupported [S9]."
    assert validate_citations(report, 2) == "Claim [S1]. Another claim [S2]. Unsupported [unverified source]."
