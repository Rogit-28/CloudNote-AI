\"\"\"Tests for entity extraction.\"\"\"

import pytest

from cloudnote_ai.agents.entities import (
    Entity,
    Relation,
    extract_entities_pattern,
)


def test_wiki_link_extraction():
    text = "Check out [[React]] and [[TypeScript]] for frontend."
    entities, relations = extract_entities_pattern(text)
    names = {e.name for e in entities}
    assert "React" in names
    assert "TypeScript" in names


def test_mention_extraction():
    text = "Assigned to @alice and @bob for review."
    entities, _ = extract_entities_pattern(text)
    names = {e.name for e in entities}
    assert "alice" in names
    assert "bob" in names
    assert all(e.entity_type == "person" for e in entities)


def test_hashtag_extraction():
    text = "This relates to #security and #performance."
    entities, _ = extract_entities_pattern(text)
    names = {e.name for e in entities}
    assert "security" in names
    assert "performance" in names


def test_empty_text():
    entities, relations = extract_entities_pattern("")
    assert len(entities) == 0
    assert len(relations) == 0


def test_no_entities():
    text = "Just some regular text without any special patterns."
    entities, relations = extract_entities_pattern(text)
    assert len(entities) == 0


def test_deduplication():
    text = "Use [[React]] for the frontend. [[React]] is great."
    entities, _ = extract_entities_pattern(text)
    react_entities = [e for e in entities if e.name == "React"]
    assert len(react_entities) == 1


def test_entity_to_dict():
    entity = Entity(
        id="e1",
        name="React",
        entity_type="tool",
        description="A JavaScript library",
        source_page_id="p1",
    )
    d = entity.to_dict()
    assert d["name"] == "React"
    assert d["entity_type"] == "tool"
    assert d["source_page_id"] == "p1"


def test_relation_to_dict():
    rel = Relation(
        source_entity="React",
        target_entity="JavaScript",
        relation_type="part_of",
        weight=0.9,
    )
    d = rel.to_dict()
    assert d["source"] == "React"
    assert d["target"] == "JavaScript"
    assert d["type"] == "part_of"
