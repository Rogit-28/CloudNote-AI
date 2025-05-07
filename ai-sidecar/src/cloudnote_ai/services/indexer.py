\"\"\"Block indexing pipeline for vectorizing document content.\"\"\"

from __future__ import annotations

import hashlib
import logging
from typing import Any
from uuid import uuid4

from cloudnote_ai.services.embedding_service import EmbeddingService
from cloudnote_ai.services.qdrant_client import QdrantService, BLOCKS_COLLECTION

logger = logging.getLogger(__name__)

# Maximum chunk size in characters before splitting
MAX_CHUNK_SIZE = 512
CHUNK_OVERLAP = 64


def _chunk_text(text: str, max_size: int = MAX_CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    \"\"\"Split text into overlapping chunks for embedding.\"\"\"
    if len(text) <= max_size:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = start + max_size
        # Try to break at sentence boundary
        if end < len(text):
            last_period = text.rfind(". ", start, end)
            last_newline = text.rfind("\n", start, end)
            break_point = max(last_period, last_newline)
            if break_point > start:
                end = break_point + 1

        chunks.append(text[start:end].strip())
        start = end - overlap

    return [c for c in chunks if c]


def _content_hash(text: str) -> str:
    \"\"\"Generate a content hash to detect changes.\"\"\"
    return hashlib.sha256(text.encode()).hexdigest()[:16]


class BlockIndexer:
    \"\"\"Indexes document blocks into vector storage for semantic search.\"\"\"

    def __init__(self) -> None:
        self.embedding_service = EmbeddingService.get_instance()
        self.qdrant = QdrantService.get_instance()

    async def index_blocks(
        self,
        workspace_id: str,
        page_id: str,
        blocks: list[dict[str, Any]],
    ) -> int:
        \"\"\"Index a list of blocks from a page.

        Returns the number of vectors upserted.
        \"\"\"
        # Delete existing vectors for this page
        await self.qdrant.delete_by_filter(
            BLOCKS_COLLECTION,
            {"page_id": page_id},
        )

        # Extract text from blocks
        texts_with_meta: list[tuple[str, dict[str, Any]]] = []
        for block in blocks:
            block_text = self._extract_block_text(block)
            if not block_text or len(block_text.strip()) < 10:
                continue

            chunks = _chunk_text(block_text)
            for i, chunk in enumerate(chunks):
                meta = {
                    "workspace_id": workspace_id,
                    "page_id": page_id,
                    "block_id": block.get("id", str(uuid4())),
                    "block_type": block.get("type", "paragraph"),
                    "chunk_index": i,
                    "content_hash": _content_hash(chunk),
                    "text": chunk,
                }
                texts_with_meta.append((chunk, meta))

        if not texts_with_meta:
            return 0

        # Generate embeddings in batch
        texts = [t for t, _ in texts_with_meta]
        embeddings = self.embedding_service.embed_batch(texts)

        # Build points for Qdrant
        points = []
        for (_, meta), embedding in zip(texts_with_meta, embeddings):
            points.append({
                "id": str(uuid4()),
                "vector": embedding,
                "payload": meta,
            })

        await self.qdrant.upsert_points(BLOCKS_COLLECTION, points)
        logger.info(
            "Indexed %d chunks from page %s in workspace %s",
            len(points), page_id, workspace_id,
        )
        return len(points)

    def _extract_block_text(self, block: dict[str, Any]) -> str:
        \"\"\"Extract searchable text from a block.\"\"\"
        block_type = block.get("type", "paragraph")
        content = block.get("content", "")

        if isinstance(content, str):
            return content

        # Handle rich text content (array of text runs)
        if isinstance(content, list):
            parts = []
            for item in content:
                if isinstance(item, dict):
                    parts.append(item.get("text", ""))
                elif isinstance(item, str):
                    parts.append(item)
            return " ".join(parts)

        return str(content)

    async def delete_page_index(self, page_id: str) -> None:
        \"\"\"Remove all indexed blocks for a page.\"\"\"
        await self.qdrant.delete_by_filter(
            BLOCKS_COLLECTION,
            {"page_id": page_id},
        )
        logger.info("Deleted index for page %s", page_id)

    async def delete_workspace_index(self, workspace_id: str) -> None:
        \"\"\"Remove all indexed blocks for a workspace.\"\"\"
        await self.qdrant.delete_by_filter(
            BLOCKS_COLLECTION,
            {"workspace_id": workspace_id},
        )
        logger.info("Deleted index for workspace %s", workspace_id)
