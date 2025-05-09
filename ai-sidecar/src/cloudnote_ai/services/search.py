\"\"\"Semantic search service using embeddings and Qdrant.\"\"\"

from __future__ import annotations

import logging
from typing import Any

from cloudnote_ai.services.embedding_service import EmbeddingService
from cloudnote_ai.services.qdrant_client import QdrantService, BLOCKS_COLLECTION

logger = logging.getLogger(__name__)


class SearchService:
    \"\"\"Provides semantic search over indexed document blocks.\"\"\"

    def __init__(self) -> None:
        self.embedding_service = EmbeddingService.get_instance()
        self.qdrant = QdrantService.get_instance()

    async def search(
        self,
        query: str,
        workspace_id: str,
        limit: int = 10,
        threshold: float = 0.7,
    ) -> list[dict[str, Any]]:
        \"\"\"Search for blocks semantically similar to the query.

        Returns list of dicts with document_id, chunk_id, score, text.
        \"\"\"
        # Embed the query
        query_vector = self.embedding_service.embed_text(query)

        # Search Qdrant with workspace filter
        results = await self.qdrant.search(
            collection=BLOCKS_COLLECTION,
            query_vector=query_vector,
            limit=limit,
            score_threshold=threshold,
            filter_conditions={"workspace_id": workspace_id},
        )

        # Map to response format
        search_results = []
        for hit in results:
            payload = hit.get("payload", {})
            search_results.append({
                "document_id": payload.get("page_id", ""),
                "chunk_id": payload.get("block_id", ""),
                "score": hit["score"],
                "text": payload.get("text", ""),
                "block_type": payload.get("block_type", "paragraph"),
                "page_id": payload.get("page_id", ""),
            })

        return search_results

    async def find_related_blocks(
        self,
        block_text: str,
        workspace_id: str,
        exclude_page_id: str | None = None,
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        \"\"\"Find blocks related to given text, optionally excluding a page.\"\"\"
        query_vector = self.embedding_service.embed_text(block_text)

        results = await self.qdrant.search(
            collection=BLOCKS_COLLECTION,
            query_vector=query_vector,
            limit=limit + 5,  # fetch extra to filter
            score_threshold=0.6,
            filter_conditions={"workspace_id": workspace_id},
        )

        related = []
        for hit in results:
            payload = hit.get("payload", {})
            if exclude_page_id and payload.get("page_id") == exclude_page_id:
                continue
            related.append({
                "page_id": payload.get("page_id", ""),
                "block_id": payload.get("block_id", ""),
                "score": hit["score"],
                "text": payload.get("text", ""),
                "block_type": payload.get("block_type", "paragraph"),
            })
            if len(related) >= limit:
                break

        return related

    async def get_context_for_rag(
        self,
        query: str,
        workspace_id: str,
        max_chunks: int = 8,
        max_tokens: int = 3000,
    ) -> list[dict[str, Any]]:
        \"\"\"Retrieve context chunks for RAG pipeline.

        Returns chunks optimized for inclusion in LLM prompts.
        \"\"\"
        results = await self.search(
            query=query,
            workspace_id=workspace_id,
            limit=max_chunks,
            threshold=0.5,
        )

        # Estimate token count (~4 chars per token) and trim
        context_chunks = []
        total_chars = 0
        char_limit = max_tokens * 4

        for result in results:
            text = result.get("text", "")
            if total_chars + len(text) > char_limit:
                break
            context_chunks.append(result)
            total_chars += len(text)

        return context_chunks
