"""Centralized application configuration."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Autonomous AI Research Agent"
    app_env: str = "development"
    log_level: str = "INFO"
    host: str = "0.0.0.0"
    port: int = 8000

    nanogpt_api_key: str | None = None
    nanogpt_base_url: str = "https://api.nano-gpt.com/api/v1"
    nanogpt_model: str = ""

    tavily_api_key: str | None = None
    tavily_search_depth: str = "basic"
    tavily_max_results: int = 5

    database_url: str = "sqlite+aiosqlite:///./research.db"

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8",
        case_sensitive=False, extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
