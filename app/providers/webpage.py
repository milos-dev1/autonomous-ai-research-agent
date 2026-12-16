"""Webpage retrieval and readable-text extraction."""

from urllib.parse import urlparse

import httpx
import trafilatura


class WebpageExtractor:
    """Fetch an HTTP(S) page and extract its main readable text."""

    def __init__(self, max_bytes: int = 2_000_000) -> None:
        self.max_bytes = max_bytes

    async def extract(self, url: str) -> str:
        """Return extracted page text, enforcing basic URL and size checks."""
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("Only absolute HTTP(S) URLs are supported")

        async with httpx.AsyncClient(
            timeout=15.0,
            follow_redirects=True,
            headers={"User-Agent": "AutonomousResearchAgent/0.1"},
        ) as client:
            async with client.stream("GET", url) as response:
                response.raise_for_status()
                chunks: list[bytes] = []
                total = 0
                async for chunk in response.aiter_bytes():
                    total += len(chunk)
                    if total > self.max_bytes:
                        raise ValueError("Webpage exceeds the configured size limit")
                    chunks.append(chunk)

        html = b"".join(chunks).decode("utf-8", errors="replace")
        text = trafilatura.extract(html, url=url, include_comments=False)
        if not text:
            raise ValueError("No readable article text could be extracted")
        return text.strip()
