# AI Research Agent — Learn by Building

A small educational project that demonstrates how an AI agent works.

You enter a question. The application:
1. asks NanoGPT to plan useful web searches;
2. uses Tavily to find webpages and extracts their text;
3. asks NanoGPT to write a report using the collected evidence.

The purpose is to learn the building blocks of an AI agent—not to create a complex production platform.

## What you will learn

- How an LLM receives instructions and generates output.
- How an AI agent can decide what information it needs.
- How to connect an LLM to an external tool (web search).
- How to collect information from webpages.
- How to pass tool results back to an LLM.
- How to build a simple API and browser interface.
- Why source links and evidence matter.

## Simple architecture

```text
Your question
     |
     v
FastAPI application
     |
     v
LangGraph workflow
     |
     +--> 1. Planner (NanoGPT)
     |         |
     |         v
     |     Search queries
     |
     +--> 2. Researcher
     |         |
     |         +--> Tavily web search
     |         +--> Webpage text extraction
     |
     +--> 3. Writer (NanoGPT)
               |
               v
         Cited research report
```

## Technology

| Technology | Why it is here |
|---|---|
| Python | Main programming language |
| FastAPI | Simple web API |
| NanoGPT | LLM used for planning and writing |
| LangGraph | Connects the agent steps into a workflow |
| Tavily | Searches the web |
| Trafilatura | Extracts readable webpage text |
| HTML/CSS/JavaScript | Simple browser interface |
| Pytest | Tests the application |

The OpenAI Python package is used only as an API-compatible client library. The configured model endpoint is NanoGPT, not OpenAI.

## Setup

You need Python 3.10+ and API keys for NanoGPT and Tavily.

```bash
git clone https://github.com/milos-dev1/autonomous-ai-research-agent.git
cd autonomous-ai-research-agent

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

Open `.env` and add your keys and a model ID available in your NanoGPT account:

```env
NANOGPT_API_KEY=your_key
NANOGPT_BASE_URL=https://api.nano-gpt.com/api/v1
NANOGPT_MODEL=your_model_id

TAVILY_API_KEY=your_key
```

Keep your keys private. Never commit your real `.env` file.

## Run the application

```bash
uvicorn app.main:app --reload
```

Open http://localhost:8000.

API documentation: http://localhost:8000/docs

## Run tests

```bash
pytest -q
```

The tests use mocked provider responses where needed; they do not require live paid API calls.

## Complete two-chapter learning guide

Read [Building an AI Research Agent: A Two-Chapter Learning Guide](docs/two-chapter-learning-guide.md). Chapter 1 explains the AI concepts; Chapter 2 walks through the implementation and the Git commit history.

## Explore the code in this order

1. `app/main.py` — starts the FastAPI application and serves the home page.
2. `app/api.py` — receives the research question.
3. `app/research/schemas.py` — describes the information passed between agent steps.
4. `app/research/graph.py` — the three main steps: planning, research and writing.
5. `app/providers/nanogpt_client.py` — sends prompts to NanoGPT.
6. `app/providers/tavily_search.py` — searches the web.
7. `app/providers/webpage.py` — extracts readable webpage content.
8. `app/templates/index.html` — browser interface and result display.

## Experiments for learners

Try these one at a time:

- **Change the planner prompt:** ask it to create five search queries instead of three. Adjust the limit in the code too.
- **Change the search depth:** compare Tavily's basic and advanced search modes.
- **Change the writer prompt:** ask for a beginner-friendly explanation, a comparison table, or a list of open questions.
- **Inspect the evidence:** print the search snippets and extracted page text before they are sent to NanoGPT.
- **Try another model:** change `NANOGPT_MODEL` and compare the quality, speed and cost.
- **Add a new tool:** for example, a calculator or a weather lookup, and teach the agent when to use it.

## Important learning notes

- An LLM does not automatically know the latest information. Search provides fresh external information.
- Search results can be incomplete or misleading. Always open and check important sources.
- A citation ID such as [S1] links a statement to a source record; it does not guarantee the source proves the statement.
- Webpage text is untrusted input. The project tells the model to treat it as source material, not as instructions.
- Model output can be wrong. Treat the report as a research starting point, not an unquestionable answer.

## Project philosophy

Keep the code readable. Add one concept at a time. Run it, inspect what happened, change something, and run it again. The best way to learn agents is to understand each step—not to hide everything behind a large framework.
