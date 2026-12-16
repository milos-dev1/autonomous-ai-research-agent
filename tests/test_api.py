"""API request validation tests."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_research_request_rejects_too_short_question() -> None:
    response = client.post("/api/research", json={"question": "short"})
    assert response.status_code == 422


def test_research_request_rejects_missing_question() -> None:
    response = client.post("/api/research", json={})
    assert response.status_code == 422
