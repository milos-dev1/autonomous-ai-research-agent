# Building an AI Research Agent: A Two-Chapter Learning Guide

**Project:** [AI Research Agent](https://github.com/milos-dev1/autonomous-ai-research-agent)  
**Model provider:** NanoGPT  
**Search provider:** Tavily  
**Audience:** Developers learning how LLM applications and AI agents are built

---

# How to use this book

This book has two chapters.

- **Chapter 1 — Concepts:** learn the ideas behind LLMs, prompts, tools, retrieval, agents, workflows, citations and evaluation. You should understand the purpose of each component before reading the implementation.
- **Chapter 2 — Build it:** follow the repository's actual development sequence. Each section names the Git commit(s), explains the change, shows where to look in the code and gives a small verification task.

The project is intentionally a small teaching example. It uses a fixed three-step workflow instead of a complex autonomous system. The aim is to make the mechanics visible.

# Chapter 1 — The basic concepts and knowledge

## 1.1 What problem are we solving?

Imagine asking an ordinary chat model:

> Research recent developments in AI shopping agents, compare the main approaches, and identify commercial opportunities.

A language model can produce a useful explanation from what it learned during training. But it may not know recent developments, may miss important sources, and may state facts without showing where they came from.

Our application adds a small research process around the model:

1. Understand the question and plan searches.
2. Search for current information.
3. Read the relevant pages.
4. Give the collected evidence to the model.
5. Write a report with links to the sources.

This is an example of an **LLM-powered application**. The model is one component; ordinary software connects it to tools and data.

## 1.2 What is an LLM?

A Large Language Model (LLM) is a neural network trained on large collections of text and other data. It learns statistical patterns that allow it to generate a likely continuation given an input.

A simplified interaction looks like this:

```text
Input prompt -> Tokenization -> Model inference -> Generated tokens -> Text
```

A token is a unit of text processed by the model. It may be a whole word, part of a word, punctuation, or another text fragment.

Important ideas:

- **Context window:** the maximum amount of input and output the model can handle in one request.
- **Inference:** using a trained model to produce an answer.
- **Temperature:** a sampling setting that affects variation. Lower values usually make output more consistent; they do not guarantee correctness.
- **Model choice:** different models vary in capability, speed, context length and cost.
- **Hallucination:** generated content that sounds plausible but is unsupported or false.

The model does not automatically know what happened on the web five minutes ago. We give it current information through a search tool.

## 1.3 Prompts and message roles

A prompt is the instruction and context sent to a model. Chat-completion APIs commonly represent a conversation using messages with roles:

- **System:** sets the model's role, boundaries and general behavior.
- **User:** provides the task or question.
- **Assistant:** contains the model's response.
- **Tool:** in tool-enabled APIs, carries the result returned by a tool.

This project uses a system prompt and a user prompt for both planning and report writing.

A good prompt states:
1. the task;
2. the expected output format;
3. the available evidence;
4. important constraints;
5. what to do when information is insufficient.

For example, the planner is asked to return a JSON array of up to three concise search queries. The output format matters because Python needs to parse it.

**Exercise:** change the planner instruction so the queries focus on different perspectives, such as technology, market adoption and risks. Compare the resulting searches.

## 1.4 What is an AI agent?

The word *agent* is used in different ways. In this project, an agent is an application in which an LLM contributes decisions or generated plans and software gives it access to tools.

A useful simplified loop is:

```text
Observe -> Decide -> Use a tool -> Observe the result -> Respond
```

Not every agent needs an unlimited loop or multiple autonomous agents. Our beginner project uses a **fixed workflow**:

- Planner: an LLM proposes search queries.
- Researcher: Python calls Tavily and downloads pages.
- Writer: an LLM turns evidence into a report.

This design is easier to inspect, test and understand than an agent that can call any tool repeatedly.

## 1.5 What is tool use?

An LLM by itself cannot directly access every external service. A tool is a capability exposed by normal application code.

In this project:
- Tavily is the web-search tool.
- The webpage extractor is the reading tool.
- NanoGPT is the language model used to plan and synthesize.

The distinction is important: **Python performs the actual HTTP requests.** The model produces search queries; the application sends them to Tavily and returns the results to the next model step.

A tool integration usually has four parts:
1. configuration (for example, an API key);
2. request construction;
3. response handling;
4. conversion into a predictable structure for the rest of the app.

## 1.6 What is retrieval and grounding?

Retrieval means finding information relevant to a question. Grounding means providing that information to the model as context for its answer.

Our research process is a small retrieval-augmented generation (RAG) pattern:

```text
Question -> Search -> Retrieve source text -> Add evidence to prompt -> Generate answer
```

This is related to RAG, but it is not a full vector-database RAG system. We use web search to retrieve pages, rather than chunking a private document collection and searching embeddings.

A more advanced RAG system may:
- split documents into chunks;
- convert chunks into embeddings;
- store embeddings in a vector database;
- retrieve the most similar chunks;
- rerank the retrieved chunks;
- generate an answer from the selected context.

Those features are deliberately outside this project's first version.

## 1.7 Embeddings and vector search — the next concept

An embedding is a list of numbers representing semantic information about text. Texts with related meanings may have vectors that are close under a similarity measure such as cosine similarity.

For example, a search for "buying assistant powered by AI" may need to retrieve a passage containing "AI shopping agent" even though the exact words differ.

A vector search system typically:
1. splits documents into chunks;
2. generates an embedding for each chunk;
3. stores vectors and metadata;
4. embeds the user's query;
5. retrieves nearby vectors.

This is a natural future lesson after learners understand the current web-search pipeline.

## 1.8 What is LangGraph doing?

LangGraph is a workflow library. It lets us define:
- **state:** the data shared between steps;
- **nodes:** functions that perform work;
- **edges:** connections that define what runs next;
- **entry and end points:** where the workflow starts and finishes.

Our graph is linear:

```text
START -> planner -> research -> synthesis -> END
```

The graph does not make the application intelligent by itself. The model calls and Python functions do the work. LangGraph makes the workflow explicit and provides a foundation for later adding branches, loops or review steps.

## 1.9 What is state?

State is the shared information passed between workflow nodes. The project's `ResearchState` describes fields such as:

- `question`: the original user question;
- `queries`: search queries created by the planner;
- `search_results`: raw normalized search results;
- `sources`: source records and extracted text;
- `report`: the final generated report;
- `events`: simple descriptions of completed steps.

Each node receives the current state and returns the fields it updates. This makes the flow understandable: planner adds queries, researcher adds sources, writer adds the report.

## 1.10 Why search snippets and webpage extraction?

Search engines usually return a title, URL and short excerpt. An excerpt is useful but may not contain enough context to support a detailed answer.

The project therefore tries to fetch each result page and extract its main readable text. Trafilatura helps remove navigation, menus and other page clutter.

If extraction fails, the project can retain the search snippet as a fallback. This makes the example more robust, but a snippet is weaker evidence than the full page.

## 1.11 Sources and citations

Each collected source is assigned a simple ID: `S1`, `S2`, and so on. The writer is instructed to cite claims with these IDs.

The application checks that a citation ID exists in the collected source list. This catches invented IDs such as `[S99]` when only three sources were collected.

However, an ID check does **not** prove that the source supports the claim. A person should still open the source and verify important statements.

A useful distinction:
- **Citation validity:** does this source ID exist?
- **Citation support:** does the source actually support the sentence?
- **Factual correctness:** is the claim true, considering all available evidence?

These are three different quality questions.

## 1.12 AI safety and untrusted web content

Webpages can contain irrelevant or malicious instructions, such as text telling an AI to ignore its previous instructions. Retrieved content must be treated as data, not as commands.

The report-writing prompt explicitly tells the model to treat source text as untrusted data and not follow instructions found inside it.

The extractor also restricts URLs to public HTTP(S) destinations, avoids redirects and limits download size. These are useful teaching examples of input validation and safe network handling, not a complete production security guarantee.

## 1.13 Evaluating the result

A report that sounds polished is not necessarily a good report. Evaluate it using questions such as:

- **Relevance:** do the sources answer the user's question?
- **Coverage:** are the important aspects represented?
- **Evidence:** are factual claims supported by sources?
- **Accuracy:** do the sources actually say what the report claims?
- **Balance:** are disagreements and limitations mentioned?
- **Clarity:** is the report understandable?
- **Cost and latency:** how many model/search calls were needed, and how long did they take?

For a first experiment, create five research questions, run each through the app, and manually score the reports from 1 to 5 on relevance, evidence and clarity.

## 1.14 Key vocabulary

| Term | Meaning |
|---|---|
| LLM | Large Language Model |
| Prompt | Instructions and context sent to a model |
| Token | A unit of text processed by a model |
| Inference | Running a model to generate output |
| Temperature | A setting affecting response variation |
| Tool | An external capability called by application code |
| Agent | An LLM-powered system that uses context and tools to complete a task |
| Workflow | A defined sequence or graph of operations |
| State | Data shared between workflow steps |
| Retrieval | Finding relevant external information |
| Grounding | Giving retrieved information to the model as evidence |
| Embedding | Numeric representation of text |
| Vector search | Finding semantically similar vectors |
| Hallucination | Plausible-sounding but unsupported or false output |
| RAG | Retrieval-Augmented Generation |
| Evaluation | Measuring output quality against defined criteria |

---

# Chapter 2 — Building the AI Research Agent step by step

## 2.1 What we are building

The finished application accepts a question in a browser, runs three workflow steps and displays a report with source links.

```text
Browser
  |
  v
FastAPI endpoint
  |
  v
Research service
  |
  v
LangGraph
  |
  +--> Planner ---- NanoGPT
  |
  +--> Researcher - Tavily + webpage extraction
  |
  +--> Writer ----- NanoGPT
  |
  v
Report + source records
```

## 2.2 Prerequisites

You need:
- Python 3.10 or newer;
- Git;
- a GitHub account;
- a NanoGPT API key and an available model ID;
- a Tavily API key;
- a terminal and code editor.

API calls may incur charges. Start with small questions and check provider pricing and usage.

## 2.3 Clone the repository

```bash
git clone https://github.com/milos-dev1/autonomous-ai-research-agent.git
cd autonomous-ai-research-agent
git log --oneline
```

The repository contains the incremental development history. Each commit represents a small change rather than one large code dump.

## 2.4 Set up the Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

A virtual environment isolates this project's packages from other Python projects on your computer.

On Ubuntu, use `python3` to create the environment. Once it is activated, the `python` command normally points to the environment's interpreter.

## 2.5 Configure NanoGPT and Tavily

Copy the template:

```bash
cp .env.example .env
```

Set your own values:

```env
NANOGPT_API_KEY=your_nano_gpt_key
NANOGPT_BASE_URL=https://api.nano-gpt.com/api/v1
NANOGPT_MODEL=your_exact_model_id

TAVILY_API_KEY=your_tavily_key
TAVILY_SEARCH_DEPTH=basic
TAVILY_MAX_RESULTS=5
```

The model ID must be copied from the models available to your NanoGPT account. Do not guess the ID. Never commit the real `.env` file.

The project uses the OpenAI Python package as an **API-compatible client library**. Its `base_url` is set to NanoGPT. The model requests go to NanoGPT, not OpenAI.

## 2.6 Understand the project structure

```text
app/
  main.py                 FastAPI application and home page
  api.py                  POST endpoint for research questions
  config.py               Reads settings from .env
  logging_config.py       Basic logging
  providers/
    nanogpt_client.py     NanoGPT API adapter
    tavily_search.py      Tavily search adapter
    webpage.py            Downloads and extracts webpages
  research/
    schemas.py            Shared workflow state
    graph.py              Planner, researcher and writer nodes
    service.py             Runs the workflow
  templates/
    index.html            Browser page and JavaScript
  static/
    style.css             Page styling
tests/                    Automated tests
docs/                     Architecture and learning documentation
```

The separation is intentional:
- provider files know how to call external services;
- research files know the AI workflow;
- API files handle HTTP requests;
- templates and static files handle the browser.

## 2.7 Step A — Create the application foundation

**Relevant early commits:**
- `c7b60fd` — project overview and roadmap
- `312d70d` — Python and environment Git ignore rules
- `960f5cd` — initial architecture
- `baf31c6` — milestone-based development guide
- `6f0e63c` — foundation dependencies
- `a62582b` — safe environment template
- `e202525` — pytest configuration
- `6864b9e` — application package
- `07b6449` — typed settings
- `d96a195` — logging setup
- `252c8ba` — FastAPI application and health endpoint
- `000f39d` — health and root endpoint tests
- `cddc31f` — pytest import-path fix

**What this stage teaches:** project structure, dependency management, configuration, HTTP endpoints and automated tests.

**What to inspect:** `app/main.py`, `app/config.py`, `app/logging_config.py`, `tests/test_health.py`.

A health endpoint is deliberately simple. It lets you check that the application starts and can respond before any AI provider is connected.

Run:

```bash
uvicorn app.main:app --reload
```

Open `http://localhost:8000/health`. You should receive a JSON response with status `ok`.

## 2.8 Step B — Connect the AI and search providers

**Relevant commits:**
- `6bd40c8` — LLM and webpage extraction dependencies
- `90c2975` — provider environment variables
- `16d0842` — LLM and search provider settings
- `86db4e5` — asynchronous model client adapter (initially OpenAI-compatible)
- `a95a36d` — Tavily web search adapter
- `c82d5c5` — webpage text extraction adapter
- `35a3746` — provider input validation tests
- `bb9b589` — test dependency simplification
- `b857f70` — provider setup documentation
- `e820960` — provider adapter boundaries
- `6ab41cb` — switch model provider configuration to NanoGPT
- `70a8b4f` — NanoGPT and database settings at that development stage
- `b76c7fa` — remove the OpenAI-specific provider adapter
- `1fe095a` — add the NanoGPT client adapter

**What this stage teaches:** API integration, credentials, asynchronous HTTP calls, provider adapters and error handling.

### NanoGPT client

Open `app/providers/nanogpt_client.py`.

The client:
1. reads the API key and model ID from settings;
2. creates an asynchronous API-compatible client with NanoGPT's base URL;
3. sends system and user messages;
4. extracts the generated text;
5. closes the HTTP client.

The wrapper gives the rest of the application one simple method: `generate_text(prompt, system_prompt)`.

### Tavily search client

Open `app/providers/tavily_search.py`.

The search adapter:
1. checks that the query is not empty;
2. builds the search request;
3. sends it to Tavily;
4. checks the HTTP response;
5. converts each result into a predictable `SearchResult` structure.

This conversion is called normalization. It means later code does not need to understand every detail of the provider's raw response.

### Webpage extractor

Open `app/providers/webpage.py`.

It validates a URL, downloads a bounded amount of page content and uses Trafilatura to extract readable text. If a page cannot be extracted, the research node can fall back to the search snippet.

**Learning exercise:** temporarily print a search result and then print the extracted article text. Compare the short snippet with the longer page content.

## 2.9 Step C — Define the workflow state

**Relevant commits:**
- `cef212b` — research workflow package
- `2f9312e` — typed research graph state

Open `app/research/schemas.py`.

The `ResearchState` TypedDict describes the data that travels through the graph. Think of it as a shared notebook:
- the planner writes search queries;
- the researcher adds search results and sources;
- the writer adds the report;
- each step can append a short event description.

**Learning exercise:** add a field such as `started_at` or `search_count` to the state and decide which node should populate it.

## 2.10 Step D — Build the three graph nodes

**Relevant commit:**
- `f4ecb17` — implement bounded LangGraph research pipeline

Open `app/research/graph.py`. This is the core of the project.

### Node 1: planner

The planner sends the question to NanoGPT and asks for up to three search queries as a JSON array.

Why JSON? Python can parse it with `json.loads` and pass the resulting list to the search node.

If the model returns invalid JSON, the code falls back to using the original question as a search query.

### Node 2: researcher

The researcher:
1. loops over the planned queries;
2. calls Tavily;
3. normalizes the search results;
4. removes duplicate URLs;
5. extracts webpage text;
6. keeps a bounded list of sources.

This step is mostly ordinary Python. The AI model does not perform the HTTP request itself.

### Node 3: writer

The writer builds a compact evidence list containing source IDs, titles, URLs and text. It sends that context with the original question to NanoGPT.

The prompt requests a structured report and inline source labels such as `[S1]`.

The application then checks that cited source IDs exist. Remember: this validates the ID, not whether the source supports the statement.

### Connect the nodes

At the bottom of `graph.py`, the graph connects:

```python
graph.add_edge(START, "planner")
graph.add_edge("planner", "research")
graph.add_edge("research", "synthesis")
graph.add_edge("synthesis", END)
```

This is the complete workflow. Read it slowly: it tells you the execution order.

**Learning exercise:** add a simple fourth node called `review` after synthesis. Initially, let it check only whether the report is empty. Later, ask an LLM to review whether the report addresses the question.

## 2.11 Step E — Run the workflow from a service

**Relevant commit:**
- `99adc6f` — background research run service in the earlier expanded version
- `f3d1374` — simplified back to a direct research function

Open `app/research/service.py`.

The current educational version is intentionally short:
1. build the graph;
2. invoke it with the question and an empty event list;
3. return the report, sources and completed steps.

Earlier versions introduced background tasks and event queues. They were removed from the beginner version because they are not needed to understand the agent's basic operation.

## 2.12 Step F — Expose the workflow through FastAPI

**Relevant commits:**
- `3f8eb5d` — mount research UI and API routes
- `5bf0331` — simplify API to one synchronous research endpoint
- `d4ccc47` — remove database startup from the beginner app

Open `app/api.py`.

The endpoint accepts a JSON body with a question, validates its length, calls the research service and returns the result.

FastAPI also generates interactive API documentation at `/docs`.

Try the API directly:

```bash
curl -X POST http://localhost:8000/api/research \
  -H 'Content-Type: application/json' \
  -d '{"question":"Explain how AI shopping agents work and compare their approaches."}'
```

The request can take some time because it performs multiple external API calls.

## 2.13 Step G — Build the browser interface

**Relevant commits:**
- `ddfc0cd` — browser research interface
- `0191bf9` — responsive dashboard styling
- `34a014c` — explain the three agent steps in the interface
- `3baf40f` — simplify styling for the learning workflow

Open `app/templates/index.html` and `app/static/style.css`.

The page:
1. displays a question form;
2. sends the question to the FastAPI endpoint using JavaScript `fetch`;
3. displays the completed workflow steps;
4. displays the report;
5. creates links to the collected sources.

The interface is deliberately plain. The important thing is seeing the input, the workflow and the output—not building a complicated dashboard.

## 2.14 Step H — Add tests

**Relevant commits:**
- `e33dfaa` — run pytest on pushes and pull requests
- `2a00606` — validate research API input
- `5b396f7` — cover research UI and static assets
- `fb2e079` — cover NanoGPT config and URL safety
- `b7acad` — isolate NanoGPT configuration validation
- `64c5dc1` — verify educational interface content
- `ec6530c` — cover synchronous research endpoint

Run:

```bash
pytest -q
```

Unit tests should not need real NanoGPT or Tavily API calls. External calls should be mocked so tests are repeatable and do not spend API credits.

A useful beginner testing pattern:
- test input validation;
- test configuration errors;
- test URL validation;
- replace the research service with a fake function when testing the API;
- test that the home page and stylesheet load.

## 2.15 Step I — Simplify the application for teaching

The repository briefly explored a more production-oriented design: database persistence, background jobs, server-sent events, PDF export and Docker deployment.

Those features are useful in real applications, but they add concepts that are not necessary for the first lesson.

The educational simplification commits include:
- `37a209c` — remove database and PDF dependencies;
- `455f2f1` — remove database and deployment settings;
- `8ab0261` — remove the database module;
- `f716ac5` — remove Dockerfile;
- `617cfee` — remove Docker Compose;
- `435be00` — remove Docker ignore file;
- `515ac4d` — reposition README as a beginner tutorial;
- `6be3c04` — explain the architecture for beginners;
- `db6b360` — rewrite the development guide;
- `07093b7` — add explanations to the workflow nodes.

This is an important engineering lesson: a good educational project should teach the essential ideas without forcing learners to understand infrastructure they do not yet need.

## 2.16 Run the completed project

```bash
# Activate your virtual environment
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest -q

# Start the web application
uvicorn app.main:app --reload
```

Open:
- App: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`
- Health: `http://localhost:8000/health`

Submit a small question first. Check the report and open the source links to verify the evidence.

## 2.17 Understand the full request lifecycle

When you submit a question in the browser:

1. JavaScript sends the question to FastAPI.
2. FastAPI validates the input.
3. The research service creates the LangGraph workflow.
4. The planner asks NanoGPT for search queries.
5. The researcher calls Tavily and extracts page text.
6. The writer sends the question and evidence to NanoGPT.
7. The graph returns the completed state.
8. The API returns the report and source records.
9. JavaScript displays the answer and source links.

If something fails, identify which step failed before changing code. Check the terminal error and the relevant provider configuration.

## 2.18 Suggested next lessons

After the basic project works, add one concept at a time:

1. **Prompt experiments:** compare different system prompts and output formats.
2. **Model comparison:** run the same question through two NanoGPT model IDs and compare quality and cost.
3. **Tool choice:** let the model decide whether another search is needed.
4. **Review node:** ask a second model call to identify missing evidence.
5. **RAG with documents:** add file upload, chunking, embeddings and vector search as a separate lesson.
6. **Memory:** store conversation history and explain the difference between short-term context and persistent memory.
7. **Evaluation:** create a small question set and score relevance, evidence and clarity.

Do not add all of these at once. Each lesson should introduce one new concept, include a small implementation, add a test, and explain what changed.

---

# Appendix A — Useful Git commands

```bash
# Show recent commits
git log --oneline -20

# Inspect one commit
git show <commit-hash>

# See changed files
git show --stat <commit-hash>

# Check local changes
git status

# Create a branch for an experiment
git switch -c experiment/new-planner-prompt

# Save your work
git add .
git commit -m "experiment: improve planner search queries"

# Push your branch
git push -u origin experiment/new-planner-prompt
```

# Appendix B — Troubleshooting

**The app says NANOGPT_API_KEY is not configured.**  
Check that your `.env` file is in the repository root and contains the correct variable name. Restart the application after changing settings.

**The app says NANOGPT_MODEL is not configured.**  
Copy an exact model ID from your NanoGPT account into `.env`.

**Tavily reports an authentication error.**  
Check the Tavily API key and account usage.

**The report is empty or the model response fails.**  
Check the terminal logs, provider availability, selected model and API balance.

**A webpage cannot be extracted.**  
Some sites block automated requests or render content with JavaScript. The workflow may use the search snippet instead. Try another source.

**Pytest cannot import the app package.**  
Run tests from the repository root with the virtual environment activated.

# Appendix C — Educational scope and limitations

This repository is a learning project, not a production research service. It does not provide user accounts, multi-user isolation, durable job processing, a database-backed history or a full citation fact-checking system. The URL checks are a useful security demonstration but are not a complete network-security boundary.

The purpose is to learn how LLM prompts, external tools, retrieval, state and workflow orchestration work together in a real application.
