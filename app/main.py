"""FastAPI application entry point."""

from contextlib import asynccontextmanager
import logging
from collections.abc import AsyncIterator
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.api import router as api_router
from app.config import get_settings
from app.database import init_db
from app.logging_config import configure_logging

settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger(__name__)
BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    logger.info("Starting %s in %s mode", settings.app_name, settings.app_env)
    await init_db()
    yield
    logger.info("Application shutdown complete")


app = FastAPI(
    title=settings.app_name,
    description="An evidence-oriented autonomous web research assistant.",
    version="0.2.0",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
app.include_router(api_router)


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "autonomous-ai-research-agent"}


@app.get("/", include_in_schema=False)
async def root(request: Request):
    return templates.TemplateResponse(
        request=request, name="index.html", context={"app_name": settings.app_name}
    )
