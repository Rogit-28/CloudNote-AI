\"\"\"LLM usage tracking service.\"\"\"

from __future__ import annotations

import logging
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class UsageRecord:
    \"\"\"A single LLM usage record.\"\"\"
    provider: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    workspace_id: str = ""
    endpoint: str = ""  # "chat", "research", "tasks", "graph"


class UsageTracker:
    \"\"\"In-memory usage tracker (production would use DB).\"\"\"

    _instance: UsageTracker | None = None

    def __init__(self) -> None:
        self._records: list[UsageRecord] = []

    @classmethod
    def get_instance(cls) -> UsageTracker:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def record(
        self,
        provider: str,
        model: str,
        usage: dict[str, int],
        workspace_id: str = "",
        endpoint: str = "",
    ) -> None:
        \"\"\"Record a usage event.\"\"\"
        record = UsageRecord(
            provider=provider,
            model=model,
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            total_tokens=usage.get("total_tokens", 0),
            workspace_id=workspace_id,
            endpoint=endpoint,
        )
        self._records.append(record)
        logger.debug(
            "Usage: %s/%s %d tokens (%s)",
            provider, model, record.total_tokens, endpoint,
        )

    def get_summary(self, workspace_id: str | None = None) -> dict[str, Any]:
        \"\"\"Get usage summary, optionally filtered by workspace.\"\"\"
        records = self._records
        if workspace_id:
            records = [r for r in records if r.workspace_id == workspace_id]

        by_provider: dict[str, dict[str, int]] = defaultdict(
            lambda: {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0, "requests": 0}
        )

        for r in records:
            stats = by_provider[r.provider]
            stats["prompt_tokens"] += r.prompt_tokens
            stats["completion_tokens"] += r.completion_tokens
            stats["total_tokens"] += r.total_tokens
            stats["requests"] += 1

        total_tokens = sum(r.total_tokens for r in records)

        return {
            "total_tokens": total_tokens,
            "total_requests": len(records),
            "by_provider": dict(by_provider),
        }

    def get_recent(self, limit: int = 50) -> list[dict[str, Any]]:
        \"\"\"Get recent usage records.\"\"\"
        recent = sorted(self._records, key=lambda r: r.timestamp, reverse=True)[:limit]
        return [
            {
                "provider": r.provider,
                "model": r.model,
                "tokens": r.total_tokens,
                "endpoint": r.endpoint,
                "timestamp": r.timestamp,
            }
            for r in recent
        ]
