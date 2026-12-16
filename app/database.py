"""Async SQLAlchemy database setup and research run model."""

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import DateTime, String, Text, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.config import get_settings


class Base(DeclarativeBase):
    pass


class ResearchRun(Base):
    __tablename__ = "research_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    question: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="completed")
    report: Mapped[str | None] = mapped_column(Text, nullable=True)
    sources_json: Mapped[str] = mapped_column(Text, default="[]")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


settings = get_settings()
engine = create_async_engine(settings.database_url, echo=False)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def init_db() -> None:
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


async def save_run(question: str, report: str, sources_json: str, status: str = "completed") -> str:
    async with SessionLocal() as session:
        run = ResearchRun(question=question, report=report, sources_json=sources_json, status=status)
        session.add(run)
        await session.commit()
        return run.id


async def list_runs(limit: int = 30) -> list[ResearchRun]:
    async with SessionLocal() as session:
        result = await session.execute(select(ResearchRun).order_by(ResearchRun.created_at.desc()).limit(limit))
        return list(result.scalars().all())


async def get_run(run_id: str) -> ResearchRun | None:
    async with SessionLocal() as session:
        return await session.get(ResearchRun, run_id)
