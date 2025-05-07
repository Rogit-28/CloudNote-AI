\"\"\"Qdrant vector database client for document storage and retrieval.\"\"\"

from __future__ import annotations

import logging
from typing import Any
from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels
from qdrant_client.http.exceptions import UnexpectedResponse

from cloudnote_ai.config import settings

logger = logging.getLogger(__name__)

# Collection definitions
BLOCKS_COLLECTION = "blocks"
ENTITIES_COLLECTION = "entities"
EMBEDDING_DIM = 384  # all-MiniLM-L6-v2


class QdrantService:
    \"\"\"Manages interaction with Qdrant vector database.\"\"\"

    _instance: QdrantService | None = None

    def __init__(self, url: str | None = None) -> None:
        self.url = url or settings.qdrant_url
        self._client: QdrantClient | None = None

    @classmethod
    def get_instance(cls) -> QdrantService:
        \"\"\"Get or create singleton instance.\"\"\"
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @property
    def client(self) -> QdrantClient:
        \"\"\"Lazy-initialize the Qdrant client.\"\"\"
        if self._client is None:
            logger.info("Connecting to Qdrant at %s", self.url)
            self._client = QdrantClient(url=self.url, timeout=30)
        return self._client

    async def ensure_collections(self) -> None:
        \"\"\"Create collections if they don't exist.\"\"\"
        for collection_name in [BLOCKS_COLLECTION, ENTITIES_COLLECTION]:
            try:
                self.client.get_collection(collection_name)
                logger.info("Collection '%s' already exists", collection_name)
            except (UnexpectedResponse, Exception):
                logger.info("Creating collection '%s'", collection_name)
                self.client.create_collection(
                    collection_name=collection_name,
                    vectors_config=qmodels.VectorParams(
                        size=EMBEDDING_DIM,
                        distance=qmodels.Distance.COSINE,
                    ),
                )

    async def upsert_points(
        self,
        collection: str,
        points: list[dict[str, Any]],
    ) -> None:
        \"\"\"Upsert points into a collection.

        Each point dict should have: id (optional), vector, payload.
        \"\"\"
        qdrant_points = []
        for p in points:
            point_id = p.get("id", str(uuid4()))
            qdrant_points.append(
                qmodels.PointStruct(
                    id=point_id,
                    vector=p["vector"],
                    payload=p.get("payload", {}),
                )
            )

        self.client.upsert(
            collection_name=collection,
            points=qdrant_points,
        )
        logger.debug("Upserted %d points to '%s'", len(qdrant_points), collection)

    async def search(
        self,
        collection: str,
        query_vector: list[float],
        limit: int = 10,
        score_threshold: float | None = None,
        filter_conditions: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        \"\"\"Search for similar vectors in a collection.\"\"\"
        query_filter = None
        if filter_conditions:
            must_conditions = []
            for key, value in filter_conditions.items():
                must_conditions.append(
                    qmodels.FieldCondition(
                        key=key,
                        match=qmodels.MatchValue(value=value),
                    )
                )
            query_filter = qmodels.Filter(must=must_conditions)

        results = self.client.search(
            collection_name=collection,
            query_vector=query_vector,
            limit=limit,
            score_threshold=score_threshold,
            query_filter=query_filter,
        )

        return [
            {
                "id": str(hit.id),
                "score": hit.score,
                "payload": hit.payload or {},
            }
            for hit in results
        ]

    async def delete_by_filter(
        self,
        collection: str,
        filter_conditions: dict[str, Any],
    ) -> None:
        \"\"\"Delete points matching filter conditions.\"\"\"
        must_conditions = []
        for key, value in filter_conditions.items():
            must_conditions.append(
                qmodels.FieldCondition(
                    key=key,
                    match=qmodels.MatchValue(value=value),
                )
            )

        self.client.delete(
            collection_name=collection,
            points_selector=qmodels.FilterSelector(
                filter=qmodels.Filter(must=must_conditions),
            ),
        )

    async def get_collection_info(self, collection: str) -> dict[str, Any]:
        \"\"\"Get collection statistics.\"\"\"
        info = self.client.get_collection(collection)
        return {
            "name": collection,
            "points_count": info.points_count,
            "vectors_count": info.vectors_count,
            "status": info.status.value if info.status else "unknown",
        }
