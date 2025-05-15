\"\"\"Task extraction endpoints.\"\"\"

from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from cloudnote_ai.agents.task_agent import TaskExtractionAgent

logger = logging.getLogger(__name__)
router = APIRouter()


class TaskExtractionRequest(BaseModel):
    \"\"\"Request for task extraction.\"\"\"
    blocks: list[dict[str, Any]]
    page_id: str
    workspace_id: str
    use_llm: bool = True
    provider: str | None = None
    model: str | None = None


class TaskItem(BaseModel):
    \"\"\"An extracted task.\"\"\"
    id: str
    title: str
    description: str
    priority: str
    status: str
    source_page_id: str
    source_block_id: str
    due_date: str | None = None
    assignee: str | None = None
    tags: list[str] = []
    confidence: float = 1.0


class TaskExtractionResponse(BaseModel):
    \"\"\"Response from task extraction.\"\"\"
    tasks: list[TaskItem]
    total: int
    page_id: str


@router.post("/agents/tasks", response_model=TaskExtractionResponse)
async def extract_tasks(request: TaskExtractionRequest) -> TaskExtractionResponse:
    \"\"\"Extract tasks from document blocks.\"\"\"
    agent = TaskExtractionAgent()

    try:
        tasks = await agent.extract(
            blocks=request.blocks,
            page_id=request.page_id,
            workspace_id=request.workspace_id,
            provider=request.provider,
            model=request.model,
            use_llm=request.use_llm,
        )
    except Exception as e:
        logger.error("Task extraction failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Task extraction failed: {e}") from e

    return TaskExtractionResponse(
        tasks=[TaskItem(**t.to_dict()) for t in tasks],
        total=len(tasks),
        page_id=request.page_id,
    )
