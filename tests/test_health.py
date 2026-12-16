"""Tests for the home page and health endpoint."""

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint_returns_ok() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "autonomous-ai-research-agent"}


def test_home_page_explains_agent_steps() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "AI Research Agent" in response.text
    assert "Plan" in response.text
    assert "Research" in response.text
    assert "Write" in response.text


def test_stylesheet_is_available() -> None:
    response = client.get("/static/style.css")
    assert response.status_code == 200
