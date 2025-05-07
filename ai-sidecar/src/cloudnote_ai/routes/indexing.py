\"\"\"Block indexing endpoints.\"\"\"

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Any

from cloudnote_ai.services.indexer import BlockIndexer

router = APIRouter()


class IndexBlocksRequest(BaseModel):
    \"\"\"Request to index blocks from a page.\"\"\"
    workspace_id: str
    page_id: str
    blocks: list[dict[str, Any]]


class IndexResponse(BaseModel):
    \"\"\"Response from indexing operation.\"\"\"
    indexed_count: int
    page_id: str


class DeleteIndexRequest(BaseModel):
    \"\"\"Request to delete index for a page or workspace.\"\"\"
    page_id: str | None = None
    workspace_id: str | None = None


@router.post("/index", response_model=IndexResponse)
async def index_blocks(request: IndexBlocksRequest) -> IndexResponse:
    \"\"\"Index blocks from a page for semantic search.\"\"\"
    indexer = BlockIndexer()
    try:
        count = await indexer.index_blocks(
            workspace_id=request.workspace_id,
            page_id=request.page_id,
            blocks=request.blocks,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Indexing failed: {e}") from e

    return IndexResponse(indexed_count=count, page_id=request.page_id)


@router.delete("/index")
async def delete_index(request: DeleteIndexRequest) -> dict[str, str]:
    \"\"\"Delete indexed blocks for a page or workspace.\"\"\"
    indexer = BlockIndexer()

    if request.page_id:
        await indexer.delete_page_index(request.page_id)
        return {"status": "deleted", "scope": f"page:{request.page_id}"}
    elif request.workspace_id:
        await indexer.delete_workspace_index(request.workspace_id)
        return {"status": "deleted", "scope": f"workspace:{request.workspace_id}"}
    else:
        raise HTTPException(status_code=400, detail="Must provide page_id or workspace_id")
