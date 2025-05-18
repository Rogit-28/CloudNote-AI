\"\"\"Knowledge graph builder and manager.

Builds and maintains a knowledge graph from extracted entities
and their relations. Stores entity embeddings in Qdrant for
similarity-based graph expansion.
\"\"\"

from __future__ import annotations

import logging
from typing import Any
from uuid import uuid4

from cloudnote_ai.agents.entities import Entity, EntityExtractionAgent, Relation
from cloudnote_ai.services.embedding_service import EmbeddingService
from cloudnote_ai.services.qdrant_client import QdrantService, ENTITIES_COLLECTION

logger = logging.getLogger(__name__)


class KnowledgeGraphBuilder:
    \"\"\"Builds and queries a knowledge graph from workspace content.\"\"\"

    def __init__(self) -> None:
        self.entity_agent = EntityExtractionAgent()
        self.embedding_service = EmbeddingService.get_instance()
        self.qdrant = QdrantService.get_instance()

    async def process_page(
        self,
        blocks: list[dict[str, Any]],
        page_id: str,
        workspace_id: str,
        provider: str | None = None,
        model: str | None = None,
    ) -> dict[str, Any]:
        \"\"\"Process a page and add its entities/relations to the graph.\"\"\"
        # Extract entities and relations
        entities, relations = await self.entity_agent.extract(
            blocks=blocks,
            page_id=page_id,
            provider=provider,
            model=model,
        )

        if not entities:
            return {"entities_added": 0, "relations_added": 0}

        # Delete existing entities for this page
        await self.qdrant.delete_by_filter(
            ENTITIES_COLLECTION,
            {"page_id": page_id},
        )

        # Generate embeddings for entity names + descriptions
        entity_texts = [
            f"{e.name}: {e.description}" if e.description else e.name
            for e in entities
        ]
        embeddings = self.embedding_service.embed_batch(entity_texts)

        # Store in Qdrant
        points = []
        for entity, embedding in zip(entities, embeddings):
            entity_id = str(uuid4())
            entity.id = entity_id
            points.append({
                "id": entity_id,
                "vector": embedding,
                "payload": {
                    "workspace_id": workspace_id,
                    "page_id": page_id,
                    "name": entity.name,
                    "entity_type": entity.entity_type,
                    "description": entity.description,
                    "aliases": entity.aliases,
                    # Store relations as JSON in payload
                    "relations": [
                        r.to_dict()
                        for r in relations
                        if r.source_entity == entity.name or r.target_entity == entity.name
                    ],
                },
            })

        await self.qdrant.upsert_points(ENTITIES_COLLECTION, points)

        logger.info(
            "Added %d entities and %d relations from page %s",
            len(entities), len(relations), page_id,
        )

        return {
            "entities_added": len(entities),
            "relations_added": len(relations),
            "entities": [e.to_dict() for e in entities],
            "relations": [r.to_dict() for r in relations],
        }

    async def get_entity(
        self,
        name: str,
        workspace_id: str,
    ) -> dict[str, Any] | None:
        \"\"\"Find an entity by name using semantic search.\"\"\"
        query_vector = self.embedding_service.embed_text(name)

        results = await self.qdrant.search(
            collection=ENTITIES_COLLECTION,
            query_vector=query_vector,
            limit=1,
            score_threshold=0.8,
            filter_conditions={"workspace_id": workspace_id},
        )

        if results:
            return results[0].get("payload", {})
        return None

    async def find_related_entities(
        self,
        entity_name: str,
        workspace_id: str,
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        \"\"\"Find entities related to the given entity.\"\"\"
        query_vector = self.embedding_service.embed_text(entity_name)

        results = await self.qdrant.search(
            collection=ENTITIES_COLLECTION,
            query_vector=query_vector,
            limit=limit,
            score_threshold=0.4,
            filter_conditions={"workspace_id": workspace_id},
        )

        return [
            {
                "name": r.get("payload", {}).get("name", ""),
                "type": r.get("payload", {}).get("entity_type", ""),
                "description": r.get("payload", {}).get("description", ""),
                "score": r["score"],
                "relations": r.get("payload", {}).get("relations", []),
            }
            for r in results
        ]

    async def get_graph_data(
        self,
        workspace_id: str,
        center_entity: str | None = None,
        depth: int = 2,
        limit: int = 50,
    ) -> dict[str, Any]:
        \"\"\"Get graph data for visualization.

        Returns nodes and edges suitable for rendering.
        \"\"\"
        if center_entity:
            # Start from a specific entity and expand
            entities = await self.find_related_entities(
                center_entity, workspace_id, limit=limit,
            )
        else:
            # Get all entities (up to limit)
            # Use a generic query to retrieve entities
            query_vector = self.embedding_service.embed_text("all entities")
            results = await self.qdrant.search(
                collection=ENTITIES_COLLECTION,
                query_vector=query_vector,
                limit=limit,
                filter_conditions={"workspace_id": workspace_id},
            )
            entities = [
                {
                    "name": r.get("payload", {}).get("name", ""),
                    "type": r.get("payload", {}).get("entity_type", ""),
                    "description": r.get("payload", {}).get("description", ""),
                    "score": r["score"],
                    "relations": r.get("payload", {}).get("relations", []),
                }
                for r in results
            ]

        # Build nodes and edges
        nodes = []
        edges = []
        seen_nodes: set[str] = set()
        seen_edges: set[str] = set()

        for entity in entities:
            name = entity.get("name", "")
            if name and name not in seen_nodes:
                seen_nodes.add(name)
                nodes.append({
                    "id": name,
                    "label": name,
                    "type": entity.get("type", "concept"),
                    "description": entity.get("description", ""),
                })

            for rel in entity.get("relations", []):
                source = rel.get("source", "")
                target = rel.get("target", "")
                edge_key = f"{source}->{target}"
                if source and target and edge_key not in seen_edges:
                    seen_edges.add(edge_key)
                    # Ensure both ends exist as nodes
                    for end in [source, target]:
                        if end not in seen_nodes:
                            seen_nodes.add(end)
                            nodes.append({"id": end, "label": end, "type": "concept"})
                    edges.append({
                        "source": source,
                        "target": target,
                        "type": rel.get("type", "related_to"),
                    })

        return {"nodes": nodes, "edges": edges}
