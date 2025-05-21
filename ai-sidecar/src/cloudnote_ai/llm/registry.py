\"\"\"LLM provider registry for managing available providers.\"\"\"

from __future__ import annotations

import logging
from typing import Any

from cloudnote_ai.llm.base import BaseLLMProvider
from cloudnote_ai.config import settings

logger = logging.getLogger(__name__)


class ProviderRegistry:
    \"\"\"Registry of available LLM providers.\"\"\"

    _instance: ProviderRegistry | None = None

    def __init__(self) -> None:
        self._providers: dict[str, BaseLLMProvider] = {}
        self._register_defaults()

    @classmethod
    def get_instance(cls) -> ProviderRegistry:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _register_defaults(self) -> None:
        \"\"\"Register built-in providers.\"\"\"
        from cloudnote_ai.llm.openai_provider import OpenAIProvider
        from cloudnote_ai.llm.anthropic_provider import AnthropicProvider
        from cloudnote_ai.llm.google_provider import GoogleProvider
        from cloudnote_ai.llm.openrouter_provider import OpenRouterProvider

        self._providers["openai"] = OpenAIProvider()
        self._providers["anthropic"] = AnthropicProvider()
        self._providers["google"] = GoogleProvider()
        self._providers["openrouter"] = OpenRouterProvider()

    def register(self, provider: BaseLLMProvider) -> None:
        \"\"\"Register a new LLM provider.\"\"\"
        self._providers[provider.name] = provider
        logger.info("Registered LLM provider: %s", provider.name)

    def get_provider(self, name: str | None = None) -> BaseLLMProvider:
        \"\"\"Get a provider by name, falling back to default.\"\"\"
        provider_name = name or settings.default_llm_provider

        if provider_name not in self._providers:
            raise ValueError(
                f"Unknown provider '{provider_name}'. "
                f"Available: {list(self._providers.keys())}"
            )

        provider = self._providers[provider_name]
        if not provider.is_configured():
            raise ValueError(
                f"Provider '{provider_name}' is not configured. "
                "Please set the required API key."
            )

        return provider

    def list_providers(self) -> list[dict[str, Any]]:
        \"\"\"List all registered providers and their status.\"\"\"
        return [
            {
                "name": p.name,
                "display_name": p.display_name,
                "configured": p.is_configured(),
                "models": p.available_models(),
            }
            for p in self._providers.values()
        ]

    @property
    def available_providers(self) -> list[str]:
        \"\"\"Get names of configured providers.\"\"\"
        return [
            name for name, p in self._providers.items()
            if p.is_configured()
        ]
