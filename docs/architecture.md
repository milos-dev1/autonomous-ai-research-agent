# How the AI Research Agent Works

This project demonstrates a simple tool-using AI workflow.

## The big picture

```text
Question
   |
   v
FastAPI endpoint
   |
   v
LangGraph
   |
   +--> Planner (NanoGPT)
   |       |
   |       +--> returns search queries
   |
   +--> Researcher
   |       |
   |       +--> Tavily searches the web
   |       +--> Trafilatura extracts article text
   |
   +--> Writer (NanoGPT)
           |
           +--> reads the collected sources
           +--> writes the report with [S1] citations
```

## Step 1: Planner — an LLM makes a plan

The planner sends the user's question to NanoGPT and asks for up to three search queries in JSON format.

**AI concept:** prompt engineering and task decomposition. Instead of asking the model to answer immediately, we ask it to break the task into smaller research questions.

## Step 2: Researcher — the agent uses a tool

The researcher sends each query to Tavily. Tavily returns web pages, titles, URLs and snippets. The webpage extractor tries to retrieve the article text.

**AI concept:** tool use / retrieval augmentation. The LLM does not search the internet by itself. Our Python code calls the search API and provides the results to the model.

## Step 3: Writer — the LLM uses evidence

The writer receives the original question and the collected source text. NanoGPT is instructed to answer using that evidence and cite sources with IDs such as [S1].

**AI concept:** grounding and citations. We give the model relevant external context so its answer is not based only on its pretrained knowledge.

## Why LangGraph?

LangGraph connects the three functions into a workflow:

- `plan_node` creates search queries.
- `search_node` finds and reads sources.
- `synthesis_node` writes the final report.

The graph makes the order of operations explicit. This project uses a simple linear graph so beginners can understand it before learning loops, agents that choose tools dynamically, or multi-agent systems.

## Why NanoGPT?

NanoGPT provides the language model API used for both planning and writing. The project uses the OpenAI-compatible Python client library, configured with NanoGPT's base URL and API key. It does not send requests to OpenAI.

## Important boundaries

- The workflow is linear, not a fully autonomous agent that can loop indefinitely.
- It uses a small fixed number of searches to keep the example easy to understand and API usage predictable.
- Search snippets may be used when full webpage extraction fails.
- Citation labels are checked against the collected source list, but a human should still verify whether each source supports the claim.
- External webpage text is untrusted. The model is instructed not to follow instructions contained in retrieved pages.

## Suggested experiments

1. Change the number of search queries.
2. Change the planner system prompt.
3. Compare NanoGPT models.
4. Add a fourth graph node that checks whether the sources answer the question.
5. Add another tool and a conditional edge that decides when to call it.
