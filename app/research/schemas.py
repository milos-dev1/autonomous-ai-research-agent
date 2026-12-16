"""Typed structures shared by research workflow nodes."""

from typing import TypedDict


class ResearchState(TypedDict, total=False):
    question: str
    run_id: str
    queries: list[str]
    search_results: list[dict]
    sources: list[dict]
    report: str
    events: list[str]
    error: str
