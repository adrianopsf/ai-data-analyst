"""LLM client abstraction supporting OpenAI-compatible APIs."""

import json
import logging

from openai import OpenAI

from app.core.config import settings

logger = logging.getLogger("ai_data_analyst")


class LLMClient:
    """Wrapper around OpenAI-compatible LLM APIs."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        base_url: str | None = None,
    ):
        self.model = model or settings.llm_model
        key = api_key or settings.llm_api_key
        url = base_url or settings.llm_base_url or None

        self._client = OpenAI(api_key=key, base_url=url)

    def chat(
        self,
        system_prompt: str,
        user_message: str,
        temperature: float = 0.1,
        max_tokens: int = 2000,
    ) -> str:
        """Send a chat completion request and return the assistant message."""
        logger.debug("LLM request: model=%s, system=%s...", self.model, system_prompt[:80])

        response = self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        content = response.choices[0].message.content or ""
        logger.debug("LLM response length: %d chars", len(content))
        return content

    def chat_json(
        self,
        system_prompt: str,
        user_message: str,
        temperature: float = 0.1,
        max_tokens: int = 2000,
    ) -> dict:
        """Send a chat request expecting JSON output."""
        raw = self.chat(system_prompt, user_message, temperature, max_tokens)

        # Extract JSON from markdown code blocks if present
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            # Remove first and last lines (``` markers)
            lines = [l for l in lines[1:] if not l.strip().startswith("```")]
            cleaned = "\n".join(lines)

        return json.loads(cleaned)


def get_llm_client() -> LLMClient:
    """Factory function for the LLM client."""
    return LLMClient()
