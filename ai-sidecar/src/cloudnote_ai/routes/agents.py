\"\"\"AI agent endpoints.\"\"\"

from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from cloudnote_ai.agents.research import ResearchAgent

logger = logging.getLogger(__name__)
router = APIRouter()


class ResearchRequest(BaseModel):
    \"\"\"Request for research agent.\"\"\"
    question: str
    workspace_id: str
    provider: str | None = None
    model: str | None = None
    max_steps: int = 3


class ResearchStepResponse(BaseModel):
    \"\"\"A single research step in the response.\"\"\"
    query: str
    results_count: int


class ResearchResponse(BaseModel):
    \"\"\"Response from research agent.\"\"\"
    answer: str
    steps: list[ResearchStepResponse]
    sources: list[dict[str, Any]]
    model: str
    provider: str


@router.post("/agents/research", response_model=ResearchResponse)
async def run_research(request: ResearchRequest) -> ResearchResponse:
    \"\"\"Run the research agent on a question.\"\"\"
    agent = ResearchAgent()

    try:
        result = await agent.research(
            question=request.question,
            workspace_id=request.workspace_id,
            provider=request.provider,
            model=request.model,
            max_steps=request.max_steps,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        logger.error("Research agent failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Research failed: {e}") from e

    return ResearchResponse(
        answer=result.answer,
        steps=[
            ResearchStepResponse(query=s.query, results_count=len(s.results))
            for s in result.steps
        ],
        sources=result.sources,
        model=result.model,
        provider=result.provider,
    )
