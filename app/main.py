"""FastAPI application entry point."""

from contextlib import asynccontextmanager
import logging
from collections.abc import AsyncIterator

from fastapi import FastAPI

from app.config import get_settings
from app.logging_config import configure_logging

settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Manage application startup and shutdown."""
    logger.info("Starting %s in %s mode", settings.app_name, settings.app_env)
    yield
    logger.info("Application shutdown complete")


app = FastAPI(
    title=settings.app_name,
    description="An evidence-oriented autonomous web research assistant.",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    """Return basic process health."""
    return {"status": "ok", "service": "autonomous-ai-research-agent"}


@app.get("/", include_in_schema=False)
async def root() -> dict[str, str]:
    """Provide a simple service welcome response."""
    return {
        "name": settings.app_name,
        "status": "running",
        "docs": "/docs",
    }
