\"\"\"LLM-enhanced task extraction agent.

Uses a language model to extract tasks with richer context
than pattern matching alone.
\"\"\"

from __future__ import annotations

import json
import logging
from typing import Any

from cloudnote_ai.agents.tasks import (
    ExtractedTask,
    TaskPriority,
    TaskStatus,
    extract_tasks_from_blocks,
)
from cloudnote_ai.llm.base import LLMMessage
from cloudnote_ai.llm.registry import ProviderRegistry

logger = logging.getLogger(__name__)

TASK_EXTRACTION_PROMPT = \"\"\"You are a task extraction assistant. Analyze the following document content and extract all actionable tasks, to-dos, and action items.

For each task, provide:
- title: A concise task title
- description: Additional context if available
- priority: "high", "medium", or "low"
- due_date: If mentioned (ISO format YYYY-MM-DD), null otherwise
- assignee: If @mentioned, null otherwise
- tags: Relevant tags based on content

Return a JSON array of tasks. Example:
[
  {
    "title": "Review authentication flow",
    "description": "Check the OAuth integration for edge cases",
    "priority": "high",
    "due_date": "2025-05-15",
    "assignee": "alice",
    "tags": ["security", "auth"]
  }
]

If no tasks are found, return an empty array: []

Document content:
{content}\"\"\"


class TaskExtractionAgent:
    \"\"\"Agent that combines pattern matching and LLM for task extraction.\"\"\"

    def __init__(self) -> None:
        self.registry = ProviderRegistry.get_instance()

    async def extract(
        self,
        blocks: list[dict[str, Any]],
        page_id: str,
        workspace_id: str,
        provider: str | None = None,
        model: str | None = None,
        use_llm: bool = True,
    ) -> list[ExtractedTask]:
        \"\"\"Extract tasks using pattern matching + optional LLM enhancement.\"\"\"
        # Phase 1: Pattern-based extraction (fast, reliable)
        pattern_tasks = extract_tasks_from_blocks(blocks, page_id)

        if not use_llm:
            return pattern_tasks

        # Phase 2: LLM-enhanced extraction
        try:
            llm_tasks = await self._llm_extract(blocks, page_id, provider, model)
        except Exception as e:
            logger.warning("LLM task extraction failed, using pattern results only: %s", e)
            return pattern_tasks

        # Merge: deduplicate by title similarity
        merged = self._merge_tasks(pattern_tasks, llm_tasks)
        return merged

    async def _llm_extract(
        self,
        blocks: list[dict[str, Any]],
        page_id: str,
        provider: str | None,
        model: str | None,
    ) -> list[ExtractedTask]:
        \"\"\"Use LLM to extract tasks from blocks.\"\"\"
        # Build content string from blocks
        content_parts = []
        for block in blocks:
            content = block.get("content", "")
            if isinstance(content, list):
                parts = []
                for item in content:
                    if isinstance(item, dict):
                        parts.append(item.get("text", ""))
                    elif isinstance(item, str):
                        parts.append(item)
                content = " ".join(parts)
            if content:
                content_parts.append(str(content))

        full_content = "\n".join(content_parts)
        if not full_content.strip():
            return []

        # Truncate if too long
        if len(full_content) > 4000:
            full_content = full_content[:4000] + "\n... [truncated]"

        llm = self.registry.get_provider(provider)
        response = await llm.complete(
            messages=[
                LLMMessage(
                    role="user",
                    content=TASK_EXTRACTION_PROMPT.format(content=full_content),
                ),
            ],
            model=model,
            temperature=0.2,
            max_tokens=1024,
        )

        return self._parse_llm_response(response.content, page_id)

    def _parse_llm_response(self, content: str, page_id: str) -> list[ExtractedTask]:
        \"\"\"Parse LLM response into ExtractedTask objects.\"\"\"
        tasks = []

        # Try to find JSON array in response
        try:
            # Look for JSON array
            start = content.index("[")
            end = content.rindex("]") + 1
            data = json.loads(content[start:end])
        except (ValueError, json.JSONDecodeError):
            logger.warning("Failed to parse LLM task response")
            return []

        for item in data:
            if not isinstance(item, dict):
                continue

            title = item.get("title", "").strip()
            if not title:
                continue

            priority = TaskPriority.MEDIUM
            raw_priority = item.get("priority", "medium").lower()
            if raw_priority in ("high", "medium", "low"):
                priority = TaskPriority(raw_priority)

            task = ExtractedTask(
                title=title,
                description=item.get("description", ""),
                priority=priority,
                status=TaskStatus.OPEN,
                source_page_id=page_id,
                due_date=item.get("due_date"),
                assignee=item.get("assignee"),
                tags=item.get("tags", []),
                confidence=0.75,  # LLM-extracted tasks get slightly lower confidence
            )
            tasks.append(task)

        return tasks

    def _merge_tasks(
        self,
        pattern_tasks: list[ExtractedTask],
        llm_tasks: list[ExtractedTask],
    ) -> list[ExtractedTask]:
        \"\"\"Merge pattern and LLM tasks, deduplicating by title similarity.\"\"\"
        merged: list[ExtractedTask] = list(pattern_tasks)
        pattern_titles = {t.title.lower().strip() for t in pattern_tasks}

        for lt in llm_tasks:
            lt_lower = lt.title.lower().strip()
            # Simple dedup: skip if exact or substring match
            is_dup = False
            for pt in pattern_titles:
                if lt_lower == pt or lt_lower in pt or pt in lt_lower:
                    is_dup = True
                    break
            if not is_dup:
                merged.append(lt)

        return merged
