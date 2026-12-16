# Beginner Development Guide

This guide follows the code in the same order that the application runs. The goal is to understand each AI building block and then experiment with it.

## 1. Install Python dependencies

Use Python 3.10 or newer:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2. Configure the APIs

Copy the example environment file:

```bash
cp .env.example .env
```

Add your NanoGPT API key, a model ID available in your NanoGPT account, and your Tavily API key:

```env
NANOGPT_API_KEY=your_key
NANOGPT_BASE_URL=https://api.nano-gpt.com/api/v1
NANOGPT_MODEL=your_model_id
TAVILY_API_KEY=your_key
```

The NanoGPT model is used for two tasks: planning searches and writing the final report. Tavily is the search tool.

## 3. Start the application

```bash
uvicorn app.main:app --reload
```

Open http://localhost:8000. The API documentation is available at http://localhost:8000/docs.

## 4. Follow one request through the code

When you click **Run the agent**:

1. The browser sends your question to `POST /api/research`.
2. `app/api.py` validates the question.
3. `app/research/service.py` starts the LangGraph workflow.
4. `plan_node` asks NanoGPT for search queries.
5. `search_node` calls Tavily and extracts webpage text.
6. `synthesis_node` asks NanoGPT to write a report from the evidence.
7. The API returns the report, source list and names of the completed steps.
8. The browser displays the result.

## 5. Understand the provider adapters

- `nanogpt_client.py` contains the small wrapper around NanoGPT chat completions.
- `tavily_search.py` turns a query into a list of normalized search results.
- `webpage.py` downloads public webpages and extracts their readable text.

Keeping API code in separate files makes it easier to understand and test each external service.

## 6. Run the tests

```bash
pytest -q
```

The automated tests check the web endpoints, input validation, provider configuration and URL safety. They do not make paid calls to NanoGPT or Tavily.

## 7. Experiments

Make one change at a time and run the application again:

- Ask the planner for different or more specific search queries.
- Change the maximum number of search results.
- Print the source snippets to see exactly what the model receives.
- Change the writer prompt to request a summary, a comparison, or a beginner tutorial.
- Compare two NanoGPT models on the same research question.
- Add a fourth graph node to review the report for missing evidence.

## 8. Key ideas

**LLM:** the language model that understands prompts and generates text.

**Prompt:** instructions and context sent to the model.

**Tool:** a normal Python function or API that gives the agent an ability, such as web search.

**Agent workflow:** the sequence that decides which operation happens next. This tutorial uses a fixed sequence to make the concept clear.

**Grounding:** giving the model retrieved evidence to use when writing its answer.

**Citation:** a link from a report claim to a retrieved source. Citation formatting alone does not prove that a claim is correct.

## Learning rule

Do not add infrastructure just because a production system might need it. First understand the smallest working version. Add databases, queues, authentication, deployment and more advanced agent behavior only when you have a learning goal that requires them.
