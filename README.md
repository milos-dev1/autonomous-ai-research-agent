# Autonomous AI Research Agent

An evidence-oriented research application that turns a natural-language question into a structured report with source links and inline citations.

## Features

- NanoGPT as the LLM provider through its OpenAI-compatible API.
- Tavily web search and Trafilatura webpage extraction.
- Bounded LangGraph workflow: planning → research → synthesis.
- Source-linked report citations such as [S1] and [S2].
- FastAPI backend, browser UI, Server-Sent Events progress.
- Research history persisted with SQLAlchemy.
- PDF report export.
- SQLite for local development; PostgreSQL in Docker Compose.
- Unit tests and container deployment.

## Quick start

Use Python 3.12+:

```bash
git clone https://github.com/milos-dev1/autonomous-ai-research-agent.git
cd autonomous-ai-research-agent
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set:
- `NANOGPT_API_KEY`: create an API key in your NanoGPT account.
- `NANOGPT_MODEL`: exact model ID from NanoGPT's model list.
- `TAVILY_API_KEY`: create a Tavily API key.

NanoGPT base URL defaults to `https://api.nano-gpt.com/api/v1`. The OpenAI Python package is used only as a compatible HTTP client; requests are sent to NanoGPT.

Start the server:

```bash
uvicorn app.main:app --reload
```

Open http://localhost:8000. API docs are at http://localhost:8000/docs.

## Run tests

```bash
pytest -q
```

Tests do not require paid NanoGPT or Tavily calls.

## Docker Compose

Set NanoGPT and Tavily credentials in `.env`, then:

```bash
docker compose up --build
```

The Compose stack starts the app and PostgreSQL. It uses a local development database password; change it before any network-exposed deployment.

## API

- `POST /api/research` — submit a question.
- `GET /api/research` — recent runs.
- `GET /api/research/{run_id}` — run status.
- `GET /api/research/{run_id}/events` — SSE progress.
- `GET /api/research/{run_id}/report` — report and sources.
- `GET /api/research/{run_id}/export` — PDF download.
- `GET /health` — process health.

Example request:

```bash
curl -X POST http://localhost:8000/api/research \
  -H 'Content-Type: application/json' \
  -d '{"question":"Compare recent approaches to AI shopping agents and identify their commercial opportunities."}'
```

## Workflow and limitations

The graph makes one planning call, performs up to three Tavily searches, extracts at most eight pages, then makes one synthesis call. This bounds cost and runtime for the first release. It is not yet a continuously self-directed multi-agent system.

Retrieved pages are untrusted input. The extractor rejects private/local IP destinations and does not follow redirects. This reduces SSRF risk but does not replace a production egress proxy, DNS pinning, rate limiting, authentication, or a full security review.

SSE queues and background jobs are in-process; use a durable job queue and shared event store before running multiple app workers. Database tables are currently initialized with SQLAlchemy metadata; add reviewed Alembic migrations before evolving production schemas.

## Project documentation

- [Architecture](docs/architecture.md)
- [Development guide](docs/development-guide.md)
