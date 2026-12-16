"""Application service coordinating bounded background research runs."""

import asyncio
import json
import logging
from collections import defaultdict
from uuid import uuid4

from app.database import create_run, finish_run
from app.research.graph import build_research_graph

logger = logging.getLogger(__name__)
_run_events: dict[str, asyncio.Queue] = defaultdict(asyncio.Queue)
_background_tasks: set[asyncio.Task] = set()


def event_queue(run_id: str) -> asyncio.Queue:
    return _run_events[run_id]


async def execute_research(run_id: str, question: str) -> None:
    queue = event_queue(run_id)
    state: dict = {"run_id": run_id, "question": question, "events": []}
    try:
        await queue.put({"event": "started", "message": "Research started"})
        graph = build_research_graph()
        async for update in graph.astream(state, stream_mode="updates"):
            for node_name, values in update.items():
                state.update(values)
                await queue.put({"event": "progress", "message": f"{node_name.capitalize()} step completed"})
        await finish_run(run_id, "completed", state.get("report", ""), json.dumps(state.get("sources", [])))
        await queue.put({"event": "completed", "message": "Research completed"})
    except Exception:
        logger.exception("Research run %s failed", run_id)
        await finish_run(run_id, "failed", "Research failed. See application logs.", "[]")
        await queue.put({"event": "failed", "message": "Research failed. Check server logs."})
    finally:
        await queue.put(None)


async def start_research(question: str) -> str:
    run_id = str(uuid4())
    await create_run(run_id, question)
    task = asyncio.create_task(execute_research(run_id, question))
    _background_tasks.add(task)
    task.add_done_callback(_background_tasks.discard)
    return run_id
