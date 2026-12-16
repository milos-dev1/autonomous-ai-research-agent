"""NanoGPT chat-completions adapter (OpenAI-compatible protocol)."""

from openai import AsyncOpenAI
from app.config import get_settings


class NanoGPTClient:
    """Call NanoGPT using its OpenAI-compatible API."""

    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        settings = get_settings()
        key = api_key or settings.nanogpt_api_key
        selected_model = model or settings.nanogpt_model
        if not key:
            raise ValueError("NANOGPT_API_KEY is not configured")
        if not selected_model:
            raise ValueError("NANOGPT_MODEL is not configured; choose a model ID from NanoGPT")
        self.model = selected_model
        self._client = AsyncOpenAI(
            api_key=key,
            base_url=settings.nanogpt_base_url,
            timeout=45.0,
            max_retries=2,
        )

    async def generate_text(self, prompt: str, system_prompt: str = "You are a careful research assistant.") -> str:
        response = await self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        content = response.choices[0].message.content
        if not content:
            raise RuntimeError("NanoGPT returned an empty response")
        return content.strip()

    async def close(self) -> None:
        await self._client.close()
