"""Application settings loaded from the local .env file."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Research Agent"
    log_level: str = "INFO"

    nanogpt_api_key: str | None = None
    nanogpt_base_url: str = "https://api.nano-gpt.com/api/v1"
    nanogpt_model: str = ""

    tavily_api_key: str | None = None
    tavily_search_depth: str = "basic"
    tavily_max_results: int = 5

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
