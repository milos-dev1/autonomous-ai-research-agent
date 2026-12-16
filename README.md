# Autonomous AI Research Agent

An AI-powered research application that turns a natural-language question into a structured, evidence-backed report. The system plans research tasks, searches the web, extracts source content, analyzes evidence, and writes a report with traceable citations.

## Project goals

- Decompose complex research questions into focused sub-questions.
- Search the web and extract relevant page content.
- Preserve source URLs, titles, and evidence excerpts.
- Coordinate research steps with a LangGraph workflow.
- Synthesize findings while identifying uncertainty and conflicting evidence.
- Stream progress to a web interface.
- Persist research runs and export reports.

## Planned technology

- Python 3.12+
- FastAPI
- LangGraph
- OpenAI API (model provider)
- Tavily (web search provider)
- HTTPX and Trafilatura (page retrieval and extraction)
- PostgreSQL and SQLAlchemy
- Jinja2 and HTMX
- Server-Sent Events
- Pytest
- Docker Compose

Provider integrations will be isolated behind small interfaces so they can be replaced without redesigning the workflow.

## Development status

See [docs/architecture.md](docs/architecture.md) and [docs/development-guide.md](docs/development-guide.md).

Milestones are implemented incrementally. A feature is not considered complete until its tests and documentation are updated.

## Quick start

The local development setup will be documented as the application foundation and dependencies are introduced. Do not commit API keys or real credentials. Copy `.env.example` to `.env` when the configuration template is available.

## Responsible research

The application must distinguish retrieved evidence from model-generated interpretation. Citations must refer to sources actually retrieved during a research run. The system should surface uncertainty, source limitations, and disagreements instead of presenting unsupported claims as facts.

## License

License selection is pending.
