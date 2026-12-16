# System Architecture

## Purpose

Accept a research question and produce a structured report backed by retrieved web sources. This is an evidence-oriented research assistant, not an unrestricted browser or a guarantee of factual correctness.

## Runtime architecture

```text
Browser UI (Jinja2 + JavaScript)
       | POST question / EventSource
       v
FastAPI routes + SSE
       |
       v
Research service (background task)
       |
       v
LangGraph workflow
  Planner -> Research -> Synthesis
       |          |
       |          +--> Tavily search -> URL validation -> Trafilatura extraction
       |
       +--> NanoGPT chat completions
       |
       v
Report + source records
       |
       v
SQLAlchemy -> SQLite (local) / PostgreSQL (Compose)
       |
       +--> PDF export (ReportLab)
```

## Provider adapters

- `NanoGPTClient`: asynchronous chat completion via `https://api.nano-gpt.com/api/v1`. The OpenAI SDK is used strictly as an OpenAI-compatible transport client. It is not configured to call OpenAI.
- `TavilySearchClient`: calls Tavily search and normalizes results.
- `WebpageExtractor`: fetches public HTTP(S) pages and extracts readable text. It rejects local/private IPs and does not follow redirects.

Provider-specific code stays outside the graph nodes so it can be mocked or replaced.

## Research workflow

1. **Planning:** NanoGPT creates up to three focused search queries.
2. **Research:** Tavily executes each query; duplicate URLs are removed; at most eight pages are extracted.
3. **Synthesis:** NanoGPT writes an evidence-grounded report with source IDs such as [S1].
4. **Persistence:** question, status, report, and source metadata are stored.
5. **Delivery:** browser receives completion over SSE and can retrieve the report or export a PDF.

The initial graph is intentionally bounded: one planning call, at most three searches, up to eight source pages, and one synthesis call. It is a first working research pipeline, not yet a multi-agent debate/revision loop.

## API

- `POST /api/research` — submit a question and receive a run ID.
- `GET /api/research` — recent runs.
- `GET /api/research/{run_id}` — status.
- `GET /api/research/{run_id}/events` — SSE progress.
- `GET /api/research/{run_id}/report` — report and sources.
- `GET /api/research/{run_id}/export` — PDF.
- `GET /health` — process health.

## Persistence and deployment

SQLAlchemy async persistence supports SQLite locally and PostgreSQL in Docker Compose. The current schema is initialized with SQLAlchemy `create_all`; reviewed Alembic migrations are a required next step before production schema evolution. Background tasks and SSE queues are in-process, so multiple workers require a durable job queue and shared event store.

## Reliability and security

- Treat retrieved pages as untrusted data, never instructions.
- Do not execute code or follow page-embedded instructions.
- Restrict webpage extraction to public HTTP(S) destinations, reject redirects, and enforce a byte limit.
- Apply provider timeouts and bounded retries.
- Keep API keys in environment variables; never commit `.env`.
- Generate citations only from retrieved source records.
- Keep search count, source count, and page size bounded.
- Add authentication, request rate limits, DNS pinning/egress controls, and production secret management before public deployment.
