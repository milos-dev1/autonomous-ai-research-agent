"""Application service coordinating a research run."""

import asyncio
import json
from collections import defaultdict
from uuid import uuid4

from app.database import create_run, finish_run
from app.research.graph import build_research_graph

_run_events: dict[str, asyncio.Queue] = defaultdict(asyncio.Queue)


def event_queue(run_id: str) -> asyncio.Queue:
    return _run_events[run_id]


async def execute_research(run_id: str, question: str) -> None:
    queue = event_queue(run_id)
    try:
        await queue.put({"event": "started", "message": "Research started"})
        graph = build_research_graph()
        result = await graph.ainvoke({"run_id": run_id, "question": question, "events": []})
        await finish_run(run_id, "completed", result.get("report", ""), json.dumps(result.get("sources", [])))
        await queue.put({"event": "completed", "message": "Research completed"})
    except Exception as exc:
        await finish_run(run_id, "failed", f"Research failed: {type(exc).__name__}", "[]")
        await queue.put({"event": "failed", "message": "Research failed. Check server logs."})
    finally:
        await queue.put(None)


async def start_research(question: str) -> str:
    run_id = str(uuid4())
    await create_run(run_id, question)
    asyncio.create_task(execute_research(run_id, question))
    return run_id
