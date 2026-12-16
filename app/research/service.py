"""Run the research graph directly so beginners can follow each step."""

from app.research.graph import build_research_graph


async def research(question: str) -> dict:
    """Run planner, researcher and writer, then return the result."""
    graph = build_research_graph()
    result = await graph.ainvoke({"question": question, "events": []})
    return {
        "question": question,
        "report": result.get("report", ""),
        "sources": result.get("sources", []),
        "steps": result.get("events", []),
    }
