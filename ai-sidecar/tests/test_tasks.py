\"\"\"Tests for task extraction.\"\"\"

import pytest

from cloudnote_ai.agents.tasks import (
    ExtractedTask,
    TaskPriority,
    TaskStatus,
    extract_tasks_from_text,
    extract_tasks_from_blocks,
)


def test_checkbox_extraction():
    text = \"\"\"
    - [ ] Review pull request
    - [x] Write documentation
    - [ ] Deploy to staging
    \"\"\"
    tasks = extract_tasks_from_text(text)
    assert len(tasks) == 3
    assert tasks[0].title == "Review pull request"
    assert tasks[0].status == TaskStatus.OPEN
    assert tasks[1].title == "Write documentation"
    assert tasks[1].status == TaskStatus.DONE
    assert tasks[2].title == "Deploy to staging"
    assert tasks[2].status == TaskStatus.OPEN


def test_todo_extraction():
    text = "TODO: Fix the login flow for OAuth"
    tasks = extract_tasks_from_text(text)
    assert len(tasks) == 1
    assert tasks[0].title == "Fix the login flow for OAuth"


def test_priority_detection():
    text = "- [ ] URGENT: Fix production bug"
    tasks = extract_tasks_from_text(text)
    assert len(tasks) == 1
    assert tasks[0].priority == TaskPriority.HIGH


def test_low_priority_detection():
    text = "- [ ] Nice to have: add dark mode"
    tasks = extract_tasks_from_text(text)
    assert len(tasks) == 1
    assert tasks[0].priority == TaskPriority.LOW


def test_assignee_extraction():
    text = "- [ ] @alice Review the security audit"
    tasks = extract_tasks_from_text(text)
    assert len(tasks) == 1
    assert tasks[0].assignee == "alice"


def test_empty_text():
    tasks = extract_tasks_from_text("")
    assert len(tasks) == 0


def test_no_tasks_in_text():
    tasks = extract_tasks_from_text("This is just regular text with no tasks.")
    assert len(tasks) == 0


def test_extract_from_blocks():
    blocks = [
        {"id": "b1", "type": "paragraph", "content": "- [ ] First task"},
        {"id": "b2", "type": "paragraph", "content": "Regular text"},
        {"id": "b3", "type": "paragraph", "content": "TODO: Second task"},
    ]
    tasks = extract_tasks_from_blocks(blocks, page_id="page1")
    assert len(tasks) == 2
    assert tasks[0].source_page_id == "page1"
    assert tasks[0].source_block_id == "b1"


def test_blocks_with_rich_content():
    blocks = [
        {
            "id": "b1",
            "type": "paragraph",
            "content": [
                {"text": "- [ ] "},
                {"text": "Task from rich text"},
            ],
        },
    ]
    tasks = extract_tasks_from_blocks(blocks)
    assert len(tasks) == 1
    assert "Task from rich text" in tasks[0].title
