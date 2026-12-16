"""Research API routes, progress streaming and report export."""

import asyncio
import json
import logging
from io import BytesIO

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from xml.sax.saxutils import escape

from app.database import get_run, list_runs
from app.research.service import event_queue, start_research

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api")


class ResearchRequest(BaseModel):
    question: str = Field(min_length=12, max_length=2000)


@router.post("/research", status_code=202)
async def create_research(request: ResearchRequest) -> dict:
    run_id = await start_research(request.question.strip())
    return {"run_id": run_id, "status": "queued"}


@router.get("/research")
async def research_history() -> list[dict]:
    runs = await list_runs()
    return [
        {"id": run.id, "question": run.question, "status": run.status, "created_at": run.created_at.isoformat()}
        for run in runs
    ]


@router.get("/research/{run_id}")
async def research_status(run_id: str) -> dict:
    run = await get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Research run not found")
    return {"id": run.id, "question": run.question, "status": run.status, "created_at": run.created_at.isoformat()}


@router.get("/research/{run_id}/events")
async def research_events(run_id: str):
    run = await get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Research run not found")

    async def stream():
        queue = event_queue(run_id)
        while True:
            try:
                item = await asyncio.wait_for(queue.get(), timeout=20)
            except asyncio.TimeoutError:
                yield ": keep-alive\n\n"
                current = await get_run(run_id)
                if current and current.status in {"completed", "failed"}:
                    break
                continue
            if item is None:
                break
            yield f"event: {item['event']}\ndata: {json.dumps(item)}\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream")


@router.get("/research/{run_id}/report")
async def research_report(run_id: str) -> dict:
    run = await get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Research run not found")
    return {
        "id": run.id, "question": run.question, "status": run.status,
        "report": run.report, "sources": json.loads(run.sources_json or "[]"),
    }


@router.get("/research/{run_id}/export")
async def export_report(run_id: str):
    run = await get_run(run_id)
    if not run or not run.report:
        raise HTTPException(status_code=404, detail="Completed report not found")
    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=A4, title="Research Report")
    styles = getSampleStyleSheet()
    story = [
        Paragraph("Autonomous AI Research Report", styles["Title"]),
        Spacer(1, 14),
        Paragraph(escape(run.question), styles["Heading2"]),
        Spacer(1, 12),
    ]
    for line in run.report.splitlines():
        line = line.strip()
        if line:
            story.append(Paragraph(escape(line), styles["BodyText"]))
            story.append(Spacer(1, 6))
    sources = json.loads(run.sources_json or "[]")
    if sources:
        story.append(Paragraph("Sources", styles["Heading1"]))
        for index, source in enumerate(sources, 1):
            story.append(Paragraph(
                f"[S{index}] {escape(source.get('title', 'Source'))} — "
                f'<link href="{escape(source.get("url", ""), {"\"": "&quot;"})}">{escape(source.get("url", ""))}</link>',
                styles["BodyText"],
            ))
            story.append(Spacer(1, 5))
    document.build(story)
    buffer.seek(0)
    return StreamingResponse(
        buffer, media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="research-{run_id}.pdf"'},
    )
