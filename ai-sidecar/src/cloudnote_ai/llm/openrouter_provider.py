\"\"\"OpenRouter LLM provider — OpenAI-compatible API for hundreds of models.\"\"\"

from __future__ import annotations

import json
import logging
from typing import Any, AsyncIterator

import httpx

from cloudnote_ai.config import settings
from cloudnote_ai.llm.base import (
    BaseLLMProvider,
    LLMMessage,
    LLMResponse,
    LLMStreamChunk,
)

logger = logging.getLogger(__name__)

OPENROUTER_API_BASE = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "meta-llama/llama-3.1-8b-instruct:free"


class OpenRouterProvider(BaseLLMProvider):
    \"\"\"OpenRouter API provider (OpenAI-compatible).\"\"\"

    name = "openrouter"
    display_name = "OpenRouter"

    def __init__(self) -> None:
        self._client: httpx.AsyncClient | None = None

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                timeout=120.0,
                headers={
                    "Authorization": f"Bearer {settings.openrouter_api_key}",
                    "HTTP-Referer": "https://cloudnote.app",
                    "X-Title": "CloudNote AI",
                },
            )
        return self._client

    def is_configured(self) -> bool:
        return bool(settings.openrouter_api_key)

    def available_models(self) -> list[str]:
        return [
            "meta-llama/llama-3.1-8b-instruct:free",
            "meta-llama/llama-3.1-70b-instruct",
            "anthropic/claude-sonnet-4-20250514",
            "openai/gpt-4o",
            "openai/gpt-4o-mini",
            "google/gemini-2.0-flash-001",
            "mistralai/mistral-large-latest",
        ]

    async def complete(
        self,
        messages: list[LLMMessage],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> LLMResponse:
        model = model or DEFAULT_MODEL

        resp = await self.client.post(
            f"{OPENROUTER_API_BASE}/chat/completions",
            json={
                "model": model,
                "messages": [{"role": m.role, "content": m.content} for m in messages],
                "temperature": temperature,
                "max_tokens": max_tokens,
            },
        )
        resp.raise_for_status()
        data = resp.json()

        choice = data["choices"][0]
        usage = data.get("usage", {})

        return LLMResponse(
            content=choice["message"]["content"],
            model=model,
            provider=self.name,
            usage={
                "prompt_tokens": usage.get("prompt_tokens", 0),
                "completion_tokens": usage.get("completion_tokens", 0),
                "total_tokens": usage.get("total_tokens", 0),
            },
            finish_reason=choice.get("finish_reason", "stop"),
        )

    async def stream(
        self,
        messages: list[LLMMessage],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> AsyncIterator[LLMStreamChunk]:
        model = model or DEFAULT_MODEL

        async with self.client.stream(
            "POST",
            f"{OPENROUTER_API_BASE}/chat/completions",
            json={
                "model": model,
                "messages": [{"role": m.role, "content": m.content} for m in messages],
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": True,
            },
        ) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if not line.startswith("data: "):
                    continue

                payload = line[6:].strip()
                if payload == "[DONE]":
                    break

                try:
                    data = json.loads(payload)
                except json.JSONDecodeError:
                    continue

                choices = data.get("choices", [])
                if choices:
                    delta = choices[0].get("delta", {})
                    content = delta.get("content", "")
                    if content:
                        yield LLMStreamChunk(
                            content=content,
                            model=model,
                            provider=self.name,
                        )

        yield LLMStreamChunk(content="", done=True, model=model, provider=self.name)
