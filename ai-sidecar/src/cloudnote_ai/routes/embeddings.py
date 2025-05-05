\"\"\"Embeddings endpoints for vector search and RAG.\"\"\"

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from cloudnote_ai.services.embedding_service import EmbeddingService


router = APIRouter()


class EmbeddingRequest(BaseModel):
    \"\"\"Request to generate embeddings.\"\"\"
    text: str | list[str]
    model: str | None = None


class EmbeddingResponse(BaseModel):
    \"\"\"Response with generated embeddings.\"\"\"
    embeddings: list[list[float]]
    model: str
    dimensions: int


class SearchRequest(BaseModel):
    \"\"\"Request to search for similar documents.\"\"\"
    query: str
    workspace_id: str
    limit: int = 10
    threshold: float = 0.7


class SearchResult(BaseModel):
    \"\"\"A single search result.\"\"\"
    document_id: str
    chunk_id: str
    score: float
    text: str


class SearchResponse(BaseModel):
    \"\"\"Response with search results.\"\"\"
    results: list[SearchResult]
    query: str


@router.post("/embeddings", response_model=EmbeddingResponse)
async def generate_embeddings(request: EmbeddingRequest) -> EmbeddingResponse:
    \"\"\"Generate embeddings for text using sentence-transformers.\"\"\"
    service = EmbeddingService.get_instance()
    texts = [request.text] if isinstance(request.text, str) else request.text

    try:
        embeddings = service.embed_batch(texts)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Embedding generation failed: {e}") from e

    return EmbeddingResponse(
        embeddings=embeddings,
        model=service.model_name,
        dimensions=service.dimensions,
    )


@router.post("/search", response_model=SearchResponse)
async def semantic_search(request: SearchRequest) -> SearchResponse:
    \"\"\"Search for semantically similar documents via Qdrant.\"\"\"
    from cloudnote_ai.services.search import SearchService

    search_service = SearchService()
    try:
        results = await search_service.search(
            query=request.query,
            workspace_id=request.workspace_id,
            limit=request.limit,
            threshold=request.threshold,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {e}") from e

    return SearchResponse(
        results=[
            SearchResult(
                document_id=r["document_id"],
                chunk_id=r["chunk_id"],
                score=r["score"],
                text=r["text"],
            )
            for r in results
        ],
        query=request.query,
    )
