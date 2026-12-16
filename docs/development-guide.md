# Development Guide

## Stack

- Python 3.12+
- FastAPI + Jinja2/JavaScript + Server-Sent Events
- LangGraph workflow orchestration
- NanoGPT chat completions (OpenAI-compatible protocol)
- Tavily web search + HTTPX + Trafilatura
- SQLAlchemy async with SQLite locally / PostgreSQL in Compose
- ReportLab PDF export
- Pytest

## Local setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Set `NANOGPT_API_KEY`, `NANOGPT_MODEL`, and `TAVILY_API_KEY` in your local `.env`. The NanoGPT base URL defaults to `https://api.nano-gpt.com/api/v1`. Do not commit `.env`.

Run:

```bash
uvicorn app.main:app --reload
```

Visit `http://localhost:8000` and `http://localhost:8000/docs`.

## Tests

```bash
pytest -q
```

Unit tests validate configuration and input boundaries without calling paid APIs. Live provider tests should be opt-in and should use a dedicated key with a spending limit.

## Docker

```bash
docker compose up --build
```

Compose starts the API and PostgreSQL. Change the sample database password before any deployment outside a local development environment.

## Current workflow limits

- At most three search queries per run.
- At most eight unique pages extracted.
- 2 MB maximum per webpage.
- One planning and one synthesis model call.
- Background tasks and event queues are local to one application process.

These limits keep the first version understandable and help control API spend. A durable worker queue, shared event store, request throttling, authentication, and Alembic migrations should be added before scaling or exposing the service publicly.

## Project stages

- [x] Repository foundation and health endpoint.
- [x] NanoGPT, Tavily, and webpage provider adapters.
- [x] Bounded LangGraph planning/research/synthesis workflow.
- [x] Browser UI, API, SSE progress, and research history.
- [x] PDF export and SQLAlchemy persistence.
- [x] Dockerfile and PostgreSQL Compose service.
- [ ] Durable distributed job queue and shared progress store.
- [ ] Alembic migration workflow and production authentication/rate limits.
- [ ] Larger evaluation dataset and citation-quality scoring.

## Development principles

1. Keep provider-specific behavior behind adapters.
2. Treat web content as untrusted input.
3. Keep workflow iteration and provider spend bounded.
4. Mock external providers in unit tests.
5. Never fabricate citations or source URLs.
6. Do not claim tests passed until they have been run.
