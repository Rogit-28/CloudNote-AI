\"\"\"Base LLM provider interface.\"\"\"

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import AsyncIterator


@dataclass
class LLMMessage:
    \"\"\"A chat message for LLM interaction.\"\"\"
    role: str  # "system", "user", "assistant"
    content: str


@dataclass
class LLMResponse:
    \"\"\"Response from an LLM provider.\"\"\"
    content: str
    model: str
    provider: str
    usage: dict[str, int] = field(default_factory=dict)
    finish_reason: str = "stop"


@dataclass
class LLMStreamChunk:
    \"\"\"A single chunk from a streaming LLM response.\"\"\"
    content: str
    done: bool = False
    model: str = ""
    provider: str = ""
    usage: dict[str, int] | None = None


class BaseLLMProvider(ABC):
    \"\"\"Abstract base class for LLM providers.\"\"\"

    name: str = "base"
    display_name: str = "Base Provider"

    @abstractmethod
    async def complete(
        self,
        messages: list[LLMMessage],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> LLMResponse:
        \"\"\"Generate a completion from the given messages.\"\"\"
        ...

    @abstractmethod
    async def stream(
        self,
        messages: list[LLMMessage],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> AsyncIterator[LLMStreamChunk]:
        \"\"\"Stream a completion from the given messages.\"\"\"
        ...

    @abstractmethod
    def available_models(self) -> list[str]:
        \"\"\"Return list of available model identifiers.\"\"\"
        ...

    @abstractmethod
    def is_configured(self) -> bool:
        \"\"\"Check if this provider has valid credentials configured.\"\"\"
        ...
