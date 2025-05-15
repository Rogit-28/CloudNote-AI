\"\"\"Task extraction agent — extracts actionable tasks from document blocks.

Supports two modes:
1. Pattern-based: Fast regex extraction for common task patterns
2. LLM-enhanced: Uses language model for contextual extraction
\"\"\"

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any
from uuid import uuid4

logger = logging.getLogger(__name__)


class TaskPriority(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class TaskStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    DONE = "done"


@dataclass
class ExtractedTask:
    \"\"\"A task extracted from document content.\"\"\"
    id: str = field(default_factory=lambda: str(uuid4()))
    title: str = ""
    description: str = ""
    priority: TaskPriority = TaskPriority.MEDIUM
    status: TaskStatus = TaskStatus.OPEN
    source_page_id: str = ""
    source_block_id: str = ""
    due_date: str | None = None
    assignee: str | None = None
    tags: list[str] = field(default_factory=list)
    confidence: float = 1.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority.value,
            "status": self.status.value,
            "source_page_id": self.source_page_id,
            "source_block_id": self.source_block_id,
            "due_date": self.due_date,
            "assignee": self.assignee,
            "tags": self.tags,
            "confidence": self.confidence,
        }


# Patterns for common task indicators
TASK_PATTERNS = [
    # Checkbox patterns: - [ ] task, * [ ] task
    (r"[-*]\s*\[\s*\]\s+(.+)", TaskStatus.OPEN),
    (r"[-*]\s*\[x\]\s+(.+)", TaskStatus.DONE),
    # TODO/FIXME/HACK comments
    (r"(?:TODO|FIXME|HACK)[\s:]+(.+)", TaskStatus.OPEN),
    # Action verbs at start of line
    (r"^(?:Need to|Must|Should|Have to|Remember to)\s+(.+)", TaskStatus.OPEN),
]

PRIORITY_KEYWORDS = {
    TaskPriority.HIGH: ["urgent", "critical", "asap", "important", "blocker", "p0", "p1"],
    TaskPriority.LOW: ["nice to have", "low priority", "eventually", "someday", "p3"],
}

DATE_PATTERN = re.compile(
    r"(?:by|due|before|until|deadline)\s+"
    r"(\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{2,4}|"
    r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*\s+\d{1,2})",
    re.IGNORECASE,
)

ASSIGNEE_PATTERN = re.compile(r"@(\w+)", re.IGNORECASE)


def _detect_priority(text: str) -> TaskPriority:
    \"\"\"Detect task priority from text content.\"\"\"
    lower = text.lower()
    for priority, keywords in PRIORITY_KEYWORDS.items():
        if any(kw in lower for kw in keywords):
            return priority
    return TaskPriority.MEDIUM


def _extract_due_date(text: str) -> str | None:
    \"\"\"Extract due date from text if present.\"\"\"
    match = DATE_PATTERN.search(text)
    return match.group(1) if match else None


def _extract_assignee(text: str) -> str | None:
    \"\"\"Extract @mentioned assignee.\"\"\"
    match = ASSIGNEE_PATTERN.search(text)
    return match.group(1) if match else None


def extract_tasks_from_text(
    text: str,
    page_id: str = "",
    block_id: str = "",
) -> list[ExtractedTask]:
    \"\"\"Extract tasks from text using regex patterns.\"\"\"
    tasks: list[ExtractedTask] = []
    lines = text.split("\n")

    for line in lines:
        line = line.strip()
        if not line:
            continue

        for pattern, status in TASK_PATTERNS:
            match = re.search(pattern, line, re.IGNORECASE)
            if match:
                title = match.group(1).strip()
                if len(title) < 3:
                    continue

                task = ExtractedTask(
                    title=title,
                    status=status,
                    priority=_detect_priority(line),
                    source_page_id=page_id,
                    source_block_id=block_id,
                    due_date=_extract_due_date(line),
                    assignee=_extract_assignee(line),
                    confidence=0.9,
                )
                tasks.append(task)
                break  # One match per line

    return tasks


def extract_tasks_from_blocks(
    blocks: list[dict[str, Any]],
    page_id: str = "",
) -> list[ExtractedTask]:
    \"\"\"Extract tasks from a list of document blocks.\"\"\"
    all_tasks: list[ExtractedTask] = []

    for block in blocks:
        block_id = block.get("id", "")
        content = block.get("content", "")

        if isinstance(content, list):
            text_parts = []
            for item in content:
                if isinstance(item, dict):
                    text_parts.append(item.get("text", ""))
                elif isinstance(item, str):
                    text_parts.append(item)
            content = " ".join(text_parts)

        if isinstance(content, str) and content.strip():
            tasks = extract_tasks_from_text(content, page_id, block_id)
            all_tasks.extend(tasks)

    return all_tasks
