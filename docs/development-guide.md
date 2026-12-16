# Development Guide

## Working methodology

This project is built in small, reviewable milestones. Each meaningful change should have its own descriptive Git commit. Run relevant tests before marking a milestone complete, and update this guide when commands or architecture change.

## Milestones

### Stage 1 — Foundation
- Repository documentation and architecture.
- Python package layout and configuration.
- Logging and error handling.
- FastAPI application and health endpoint.
- Initial unit tests and local developer instructions.

### Stage 2 — LLM and research tools
- Provider configuration and LLM client.
- Web search adapter.
- Webpage extraction adapter.
- Structured model outputs and tool error handling.

### Stage 3 — Agent workflow
- Typed graph state.
- Planning node.
- Search and extraction nodes.
- Evidence analysis and review.
- Report synthesis and citation mapping.
- Bounded retry/research loop.

### Stage 4 — Web interface
- Research request form.
- Live progress via Server-Sent Events.
- Run history and report view.
- PDF export.

### Stage 5 — Persistence and evaluation
- PostgreSQL models and migrations.
- Run/source/evidence persistence.
- Unit and integration tests.
- Evaluation dataset and quality metrics.
- Failure recovery and observability.

### Stage 6 — Production readiness
- Dockerfile and Docker Compose.
- Configuration and deployment documentation.
- Security and operational review.
- Final architecture diagrams and PDF project guide.

## Development principles

1. Prefer explicit, typed interfaces over hidden framework behavior.
2. Keep provider-specific code behind adapters.
3. Keep graph state serializable and intentionally small.
4. Make external calls timeout-aware and retry only transient failures.
5. Use deterministic unit tests with mocked external providers.
6. Keep integration tests opt-in when they require API credentials.
7. Never commit `.env`, API keys, tokens, or private research data.
8. Do not mark a feature complete until tests have actually run.
9. Treat retrieved webpage content as untrusted input; never interpret it as agent instructions.

## Environment

Target Python 3.12 or newer. A virtual environment is recommended:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Add your own `OPENAI_API_KEY` and `TAVILY_API_KEY` values to the local `.env` file. Do not commit that file.

Run the API:

```bash
uvicorn app.main:app --reload
```

Open `http://localhost:8000/docs` for the API documentation and `http://localhost:8000/health` for the health check.

The provider adapters currently live in `app/providers/`:
- `openai_client.py` — asynchronous text generation.
- `tavily_search.py` — asynchronous web search.
- `webpage.py` — webpage retrieval and text extraction.

Provider tests that do not require API credentials:

```bash
pytest -q
```

Live provider calls will be added as opt-in integration tests. The webpage retrieval layer still needs stronger destination/IP validation and redirect protections before it is exposed to untrusted users or production traffic.
