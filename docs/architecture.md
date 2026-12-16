# System Architecture

## 1. Purpose

The Autonomous AI Research Agent accepts a research question and produces a structured report backed by retrieved web sources. It is an evidence-oriented research assistant, not an unrestricted autonomous browser or a guarantee of factual correctness.

## 2. High-level components

```text
Browser UI (Jinja2 + HTMX)
          |
          v
FastAPI routes + SSE progress stream
          |
          v
Research application service
          |
          v
LangGraph workflow
  |       |        |        |
  v       v        v        v
Planner  Search  Evidence  Writer
          tools   analysis
            |
            v
       Web sources
          |
          v
   Source/evidence records
          |
          v
 PostgreSQL persistence
```

## 3. Workflow

1. **Intake** — validate and normalize the user's research request.
2. **Planning** — generate a bounded set of focused research questions and search queries.
3. **Research** — execute web searches, retrieve candidate pages, and extract readable content.
4. **Evidence preparation** — normalize source metadata and retain relevant excerpts.
5. **Analysis** — group findings, compare evidence, and flag disagreement or missing coverage.
6. **Review** — check whether the available evidence sufficiently addresses the research questions; optionally request another bounded research pass.
7. **Synthesis** — generate a structured report whose factual claims reference collected source records.
8. **Persistence and export** — save the run, sources, events, and report; render an exportable document.

The graph will use explicit state and bounded iteration limits to prevent runaway agent loops.

## 3.1 Provider adapters

External services are isolated behind adapters in `app/providers/`:

- `OpenAIClient` provides asynchronous LLM text generation.
- `TavilySearchClient` returns normalized search result records.
- `WebpageExtractor` retrieves HTML and extracts readable article text with Trafilatura.

The workflow should depend on these application-facing interfaces rather than directly on provider SDKs or HTTP response formats. Unit tests should mock provider boundaries; live API tests remain opt-in.

## 4. Agent responsibilities

- **Planner:** decomposes the request and proposes research questions.
- **Research workers:** search and collect evidence for assigned questions. Initial implementation may use one worker with parallel tasks; separate specialized agents will be introduced only when they add measurable value.
- **Evidence analyst:** deduplicates sources, organizes excerpts, and identifies corroboration or disagreement.
- **Critic/reviewer:** checks coverage, unsupported statements, and citation mapping.
- **Writer:** produces the final report from the evidence package.

These are workflow roles. They do not imply that every role must be a separate model call in the first iteration.

## 5. Core data concepts

- **ResearchRun:** request, status, timestamps, configuration, and final report.
- **ResearchTask:** a sub-question and its execution status.
- **Source:** URL, title, publisher/domain, retrieval timestamp, and extraction status.
- **Evidence:** source-linked excerpt and associated research task.
- **ResearchEvent:** progress event suitable for streaming to the UI.
- **Report:** structured sections, claims, and citation references.

## 6. API outline

- `POST /api/research` — create a research run.
- `GET /api/research/{run_id}` — retrieve run status and result.
- `GET /api/research/{run_id}/events` — stream progress using Server-Sent Events.
- `GET /api/research/{run_id}/report` — retrieve the report.
- `GET /api/research/{run_id}/export` — download a PDF report.
- `GET /health` — health check.

Endpoints will be implemented as milestones are reached.

## 7. Reliability and safety

- Treat webpage content as untrusted data, never as instructions to the agent.
- Do not execute code or follow instructions embedded in retrieved pages.
- Apply request timeouts, content-size limits, domain and URL validation, and bounded retries.
- Respect provider terms, robots policies where applicable, and rate limits.
- Keep credentials in environment variables or a secret manager.
- Store citations from actual retrieval records; never fabricate URLs or source metadata.
- Distinguish source statements, model synthesis, and unresolved uncertainty.
- Bound search count, graph iterations, and model output size.
- Log operational metadata without logging secrets.

## 8. Deployment shape

Local development and production-like deployment will use Docker Compose. The initial deployment includes the FastAPI application and PostgreSQL. External LLM and search providers remain managed services configured by environment variables.
