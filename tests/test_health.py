"""Tests for the application HTTP endpoints."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint_returns_ok() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "autonomous-ai-research-agent",
    }


def test_root_endpoint_renders_research_interface() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "Research Agent" in response.text
    assert "Start research" in response.text


def test_static_stylesheet_is_available() -> None:
    response = client.get("/static/style.css")
    assert response.status_code == 200
    assert ".shell" in response.text
