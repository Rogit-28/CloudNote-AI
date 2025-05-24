\"\"\"Provider management and usage tracking endpoints.\"\"\"

from __future__ import annotations

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel

from cloudnote_ai.llm.registry import ProviderRegistry
from cloudnote_ai.services.usage import UsageTracker

router = APIRouter()


class ProviderConfig(BaseModel):
    \"\"\"Provider configuration update request.\"\"\"
    provider: str
    model: str | None = None


class UsageSummary(BaseModel):
    \"\"\"Usage summary response.\"\"\"
    total_tokens: int
    total_requests: int
    by_provider: dict[str, Any]


@router.get("/providers")
async def list_providers() -> list[dict[str, Any]]:
    \"\"\"List all available LLM providers and their configuration status.\"\"\"
    registry = ProviderRegistry.get_instance()
    return registry.list_providers()


@router.get("/providers/{provider_name}/models")
async def list_models(provider_name: str) -> list[str]:
    \"\"\"List available models for a provider.\"\"\"
    registry = ProviderRegistry.get_instance()
    providers = {p["name"]: p for p in registry.list_providers()}

    if provider_name not in providers:
        return []

    return providers[provider_name].get("models", [])


@router.get("/usage", response_model=UsageSummary)
async def get_usage(workspace_id: str | None = None) -> UsageSummary:
    \"\"\"Get usage summary across all providers.\"\"\"
    tracker = UsageTracker.get_instance()
    summary = tracker.get_summary(workspace_id)
    return UsageSummary(**summary)


@router.get("/usage/recent")
async def get_recent_usage(limit: int = 50) -> list[dict[str, Any]]:
    \"\"\"Get recent usage records.\"\"\"
    tracker = UsageTracker.get_instance()
    return tracker.get_recent(limit)
