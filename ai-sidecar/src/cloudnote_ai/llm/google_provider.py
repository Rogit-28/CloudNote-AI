\"\"\"Google Gemini LLM provider using httpx (no SDK dependency).\"\"\"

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

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta"
DEFAULT_MODEL = "gemini-2.0-flash"


class GoogleProvider(BaseLLMProvider):
    \"\"\"Google Gemini API provider via REST (httpx).\"\"\"

    name = "google"
    display_name = "Google Gemini"

    def __init__(self) -> None:
        self._client: httpx.AsyncClient | None = None

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=60.0)
        return self._client

    def is_configured(self) -> bool:
        return bool(settings.google_api_key)

    def available_models(self) -> list[str]:
        return [
            "gemini-2.0-flash",
            "gemini-1.5-pro",
            "gemini-1.5-flash",
        ]

    def _build_contents(self, messages: list[LLMMessage]) -> tuple[list[dict], str | None]:
        \"\"\"Convert messages to Gemini format.\"\"\"
        system_instruction = None
        contents = []

        for msg in messages:
            if msg.role == "system":
                system_instruction = msg.content
                continue

            role = "user" if msg.role == "user" else "model"
            contents.append({
                "role": role,
                "parts": [{"text": msg.content}],
            })

        return contents, system_instruction

    async def complete(
        self,
        messages: list[LLMMessage],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> LLMResponse:
        model = model or DEFAULT_MODEL
        contents, system_instruction = self._build_contents(messages)

        url = f"{GEMINI_API_BASE}/models/{model}:generateContent"

        body: dict[str, Any] = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens,
            },
        }
        if system_instruction:
            body["systemInstruction"] = {
                "parts": [{"text": system_instruction}]
            }

        resp = await self.client.post(
            url,
            params={"key": settings.google_api_key},
            json=body,
        )
        resp.raise_for_status()
        data = resp.json()

        # Extract response text
        content = ""
        candidates = data.get("candidates", [])
        if candidates:
            parts = candidates[0].get("content", {}).get("parts", [])
            content = "".join(p.get("text", "") for p in parts)

        # Extract usage
        usage_meta = data.get("usageMetadata", {})
        usage = {
            "prompt_tokens": usage_meta.get("promptTokenCount", 0),
            "completion_tokens": usage_meta.get("candidatesTokenCount", 0),
            "total_tokens": usage_meta.get("totalTokenCount", 0),
        }

        return LLMResponse(
            content=content,
            model=model,
            provider=self.name,
            usage=usage,
        )

    async def stream(
        self,
        messages: list[LLMMessage],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> AsyncIterator[LLMStreamChunk]:
        model = model or DEFAULT_MODEL
        contents, system_instruction = self._build_contents(messages)

        url = f"{GEMINI_API_BASE}/models/{model}:streamGenerateContent"

        body: dict[str, Any] = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens,
            },
        }
        if system_instruction:
            body["systemInstruction"] = {
                "parts": [{"text": system_instruction}]
            }

        async with self.client.stream(
            "POST",
            url,
            params={"key": settings.google_api_key, "alt": "sse"},
            json=body,
        ) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if not line.startswith("data: "):
                    continue

                try:
                    data = json.loads(line[6:])
                except json.JSONDecodeError:
                    continue

                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    text = "".join(p.get("text", "") for p in parts)
                    if text:
                        yield LLMStreamChunk(
                            content=text,
                            model=model,
                            provider=self.name,
                        )

        yield LLMStreamChunk(content="", done=True, model=model, provider=self.name)
