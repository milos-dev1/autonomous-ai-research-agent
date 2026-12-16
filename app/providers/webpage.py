"""Webpage retrieval and readable-text extraction with SSRF protections."""

import ipaddress
import socket
from urllib.parse import urlparse

import httpx
import trafilatura


class WebpageExtractor:
    """Fetch public HTTP(S) pages and extract readable text."""

    def __init__(self, max_bytes: int = 2_000_000) -> None:
        self.max_bytes = max_bytes

    @staticmethod
    def _validate_url(url: str) -> None:
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("Only absolute HTTP(S) URLs are supported")
        if parsed.username or parsed.password:
            raise ValueError("URLs containing credentials are not supported")
        host = parsed.hostname.lower()
        if host in {"localhost", "localhost.localdomain"} or host.endswith(".local"):
            raise ValueError("Local network destinations are not allowed")
        try:
            addresses = {ipaddress.ip_address(host)}
        except ValueError:
            try:
                addresses = {
                    ipaddress.ip_address(item[4][0])
                    for item in socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80))
                }
            except socket.gaierror as exc:
                raise ValueError("Unable to resolve webpage hostname") from exc
        if not addresses or any(not address.is_global for address in addresses):
            raise ValueError("Non-public network destinations are not allowed")

    async def extract(self, url: str) -> str:
        self._validate_url(url)
        async with httpx.AsyncClient(
            timeout=15.0,
            follow_redirects=False,
            headers={"User-Agent": "AutonomousResearchAgent/0.2"},
        ) as client:
            async with client.stream("GET", url) as response:
                if 300 <= response.status_code < 400:
                    raise ValueError("Redirects are not followed by the extractor")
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
