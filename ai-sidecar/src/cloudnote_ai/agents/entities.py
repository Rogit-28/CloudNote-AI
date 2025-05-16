\"\"\"Entity extraction from document blocks.

Extracts named entities (people, concepts, tools, etc.) for
knowledge graph construction.
\"\"\"

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field
from typing import Any

from cloudnote_ai.llm.base import LLMMessage
from cloudnote_ai.llm.registry import ProviderRegistry

logger = logging.getLogger(__name__)


@dataclass
class Entity:
    \"\"\"An extracted entity.\"\"\"
    id: str = ""
    name: str = ""
    entity_type: str = "concept"  # person, concept, tool, project, location, org
    description: str = ""
    source_page_id: str = ""
    source_block_id: str = ""
    aliases: list[str] = field(default_factory=list)
    properties: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "entity_type": self.entity_type,
            "description": self.description,
            "source_page_id": self.source_page_id,
            "source_block_id": self.source_block_id,
            "aliases": self.aliases,
            "properties": self.properties,
        }


@dataclass
class Relation:
    \"\"\"A relation between two entities.\"\"\"
    source_entity: str  # entity name
    target_entity: str  # entity name
    relation_type: str  # "related_to", "depends_on", "part_of", etc.
    weight: float = 1.0
    source_page_id: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source_entity,
            "target": self.target_entity,
            "type": self.relation_type,
            "weight": self.weight,
            "source_page_id": self.source_page_id,
        }


ENTITY_EXTRACTION_PROMPT = \"\"\"Analyze the following document content and extract:
1. Named entities (people, concepts, tools, projects, organizations, locations)
2. Relations between entities

Return JSON in this exact format:
{{
  "entities": [
    {{"name": "Entity Name", "type": "concept", "description": "Brief description"}}
  ],
  "relations": [
    {{"source": "Entity A", "target": "Entity B", "type": "related_to"}}
  ]
}}

Relation types: related_to, depends_on, part_of, uses, created_by, assigned_to

Document content:
{content}\"\"\"

# Common patterns for quick entity detection
WIKI_LINK_PATTERN = re.compile(r"\[\[([^\]]+)\]\]")
MENTION_PATTERN = re.compile(r"@(\w+)")
HASHTAG_PATTERN = re.compile(r"#(\w+)")


def extract_entities_pattern(text: str, page_id: str = "") -> tuple[list[Entity], list[Relation]]:
    \"\"\"Fast pattern-based entity extraction.\"\"\"
    entities: list[Entity] = []
    relations: list[Relation] = []
    seen_names: set[str] = set()

    # Wiki links -> concept entities
    for match in WIKI_LINK_PATTERN.finditer(text):
        name = match.group(1).strip()
        if name and name.lower() not in seen_names:
            seen_names.add(name.lower())
            entities.append(Entity(
                name=name,
                entity_type="concept",
                source_page_id=page_id,
            ))

    # @mentions -> person entities
    for match in MENTION_PATTERN.finditer(text):
        name = match.group(1).strip()
        if name and name.lower() not in seen_names:
            seen_names.add(name.lower())
            entities.append(Entity(
                name=name,
                entity_type="person",
                source_page_id=page_id,
            ))

    # #hashtags -> concept entities
    for match in HASHTAG_PATTERN.finditer(text):
        name = match.group(1).strip()
        if name and name.lower() not in seen_names:
            seen_names.add(name.lower())
            entities.append(Entity(
                name=name,
                entity_type="concept",
                source_page_id=page_id,
            ))

    return entities, relations


class EntityExtractionAgent:
    \"\"\"Extracts entities using patterns + LLM.\"\"\"

    def __init__(self) -> None:
        self.registry = ProviderRegistry.get_instance()

    async def extract(
        self,
        blocks: list[dict[str, Any]],
        page_id: str,
        provider: str | None = None,
        model: str | None = None,
        use_llm: bool = True,
    ) -> tuple[list[Entity], list[Relation]]:
        \"\"\"Extract entities and relations from blocks.\"\"\"
        # Build text from blocks
        text_parts = []
        for block in blocks:
            content = block.get("content", "")
            if isinstance(content, list):
                parts = [
                    item.get("text", "") if isinstance(item, dict) else str(item)
                    for item in content
                ]
                content = " ".join(parts)
            if content:
                text_parts.append(str(content))

        full_text = "\n".join(text_parts)

        # Pattern extraction
        pattern_entities, pattern_relations = extract_entities_pattern(full_text, page_id)

        if not use_llm or not full_text.strip():
            return pattern_entities, pattern_relations

        # LLM extraction
        try:
            llm_entities, llm_relations = await self._llm_extract(full_text, page_id, provider, model)
        except Exception as e:
            logger.warning("LLM entity extraction failed: %s", e)
            return pattern_entities, pattern_relations

        # Merge
        all_entities = self._merge_entities(pattern_entities, llm_entities)
        all_relations = pattern_relations + llm_relations

        return all_entities, all_relations

    async def _llm_extract(
        self,
        text: str,
        page_id: str,
        provider: str | None,
        model: str | None,
    ) -> tuple[list[Entity], list[Relation]]:
        \"\"\"Use LLM for entity extraction.\"\"\"
        if len(text) > 4000:
            text = text[:4000] + "\n... [truncated]"

        llm = self.registry.get_provider(provider)
        response = await llm.complete(
            messages=[
                LLMMessage(
                    role="user",
                    content=ENTITY_EXTRACTION_PROMPT.format(content=text),
                ),
            ],
            model=model,
            temperature=0.2,
            max_tokens=1024,
        )

        return self._parse_response(response.content, page_id)

    def _parse_response(
        self, content: str, page_id: str,
    ) -> tuple[list[Entity], list[Relation]]:
        \"\"\"Parse LLM JSON response.\"\"\"
        entities: list[Entity] = []
        relations: list[Relation] = []

        try:
            start = content.index("{")
            end = content.rindex("}") + 1
            data = json.loads(content[start:end])
        except (ValueError, json.JSONDecodeError):
            return entities, relations

        for e in data.get("entities", []):
            if not isinstance(e, dict) or not e.get("name"):
                continue
            entities.append(Entity(
                name=e["name"],
                entity_type=e.get("type", "concept"),
                description=e.get("description", ""),
                source_page_id=page_id,
            ))

        for r in data.get("relations", []):
            if not isinstance(r, dict):
                continue
            if r.get("source") and r.get("target"):
                relations.append(Relation(
                    source_entity=r["source"],
                    target_entity=r["target"],
                    relation_type=r.get("type", "related_to"),
                    source_page_id=page_id,
                ))

        return entities, relations

    def _merge_entities(
        self, pattern: list[Entity], llm: list[Entity],
    ) -> list[Entity]:
        \"\"\"Merge entity lists, deduplicating by name.\"\"\"
        merged: list[Entity] = list(pattern)
        seen = {e.name.lower() for e in pattern}

        for e in llm:
            if e.name.lower() not in seen:
                seen.add(e.name.lower())
                merged.append(e)

        return merged
