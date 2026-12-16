"""Tests for the simple research API."""

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_research_request_rejects_too_short_question() -> None:
    response = client.post("/api/research", json={"question": "short"})
    assert response.status_code == 422


def test_research_request_rejects_missing_question() -> None:
    response = client.post("/api/research", json={})
    assert response.status_code == 422


def test_research_endpoint_returns_report(monkeypatch) -> None:
    async def fake_research(question: str) -> dict:
        return {
            "question": question,
            "report": "Example report [S1]",
            "sources": [{"title": "Example", "url": "https://example.com"}],
            "steps": ["Plan", "Research", "Write"],
        }

    monkeypatch.setattr("app.api.research", fake_research)
    response = client.post("/api/research", json={"question": "Explain how AI agents work"})
    assert response.status_code == 200
    assert response.json()["report"] == "Example report [S1]"
    assert len(response.json()["sources"]) == 1
    assert response.json()["steps"] == ["Plan", "Research", "Write"]
