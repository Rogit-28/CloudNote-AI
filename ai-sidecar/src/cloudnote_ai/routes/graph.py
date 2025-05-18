\"\"\"Knowledge graph endpoints.\"\"\"

from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from cloudnote_ai.agents.graph import KnowledgeGraphBuilder

logger = logging.getLogger(__name__)
router = APIRouter()


class GraphBuildRequest(BaseModel):
    \"\"\"Request to build graph from page blocks.\"\"\"
    blocks: list[dict[str, Any]]
    page_id: str
    workspace_id: str
    provider: str | None = None
    model: str | None = None


class GraphBuildResponse(BaseModel):
    \"\"\"Response from graph building.\"\"\"
    entities_added: int
    relations_added: int
    entities: list[dict[str, Any]]
    relations: list[dict[str, Any]]


class GraphQueryRequest(BaseModel):
    \"\"\"Request to query the knowledge graph.\"\"\"
    workspace_id: str
    entity_name: str | None = None
    depth: int = 2
    limit: int = 50


class GraphDataResponse(BaseModel):
    \"\"\"Graph data for visualization.\"\"\"
    nodes: list[dict[str, Any]]
    edges: list[dict[str, Any]]


@router.post("/agents/graph/build", response_model=GraphBuildResponse)
async def build_graph(request: GraphBuildRequest) -> GraphBuildResponse:
    \"\"\"Process a page and add entities/relations to the knowledge graph.\"\"\"
    builder = KnowledgeGraphBuilder()

    try:
        result = await builder.process_page(
            blocks=request.blocks,
            page_id=request.page_id,
            workspace_id=request.workspace_id,
            provider=request.provider,
            model=request.model,
        )
    except Exception as e:
        logger.error("Graph building failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Graph building failed: {e}") from e

    return GraphBuildResponse(**result)


@router.post("/agents/graph/query", response_model=GraphDataResponse)
async def query_graph(request: GraphQueryRequest) -> GraphDataResponse:
    \"\"\"Query the knowledge graph for visualization data.\"\"\"
    builder = KnowledgeGraphBuilder()

    try:
        data = await builder.get_graph_data(
            workspace_id=request.workspace_id,
            center_entity=request.entity_name,
            depth=request.depth,
            limit=request.limit,
        )
    except Exception as e:
        logger.error("Graph query failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Graph query failed: {e}") from e

    return GraphDataResponse(**data)


@router.get("/agents/graph/entity/{entity_name}")
async def get_entity(entity_name: str, workspace_id: str) -> dict[str, Any]:
    \"\"\"Get details for a specific entity.\"\"\"
    builder = KnowledgeGraphBuilder()

    entity = await builder.get_entity(entity_name, workspace_id)
    if not entity:
        raise HTTPException(status_code=404, detail=f"Entity '{entity_name}' not found")

    return entity
