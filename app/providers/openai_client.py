"""Small asynchronous adapter for OpenAI chat completions."""

from openai import AsyncOpenAI

from app.config import get_settings


class OpenAIClient:
    """Generate text without exposing OpenAI SDK details to application code."""

    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        settings = get_settings()
        resolved_key = api_key or settings.openai_api_key
        if not resolved_key:
            raise ValueError("OPENAI_API_KEY is not configured")

        self.model = model or settings.openai_model
        self._client = AsyncOpenAI(api_key=resolved_key, timeout=30.0, max_retries=2)

    async def generate_text(
        self,
        prompt: str,
        system_prompt: str = "You are a careful research assistant.",
    ) -> str:
        """Return a single text response from the configured model."""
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
            raise RuntimeError("The LLM provider returned an empty response")
        return content.strip()

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._client.close()
