"""Simple API: accept a question and return an AI-generated research report."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.research.service import research

router = APIRouter(prefix="/api")


class ResearchRequest(BaseModel):
    question: str = Field(min_length=12, max_length=2000)


@router.post("/research")
async def create_research(request: ResearchRequest) -> dict:
    """Run the research workflow and return its report."""
    try:
        return await research(request.question.strip())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="The research workflow failed. Check your NanoGPT and Tavily settings.",
        ) from exc
