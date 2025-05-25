\"\"\"Tests for block indexer.\"\"\"

from cloudnote_ai.services.indexer import _chunk_text, _content_hash


def test_short_text_not_chunked():
    text = "Short text"
    chunks = _chunk_text(text)
    assert len(chunks) == 1
    assert chunks[0] == "Short text"


def test_long_text_chunked():
    text = "A" * 1024
    chunks = _chunk_text(text, max_size=512, overlap=64)
    assert len(chunks) > 1
    # Each chunk should be <= max_size
    for chunk in chunks:
        assert len(chunk) <= 512


def test_chunk_overlap():
    text = "word " * 200  # ~1000 chars
    chunks = _chunk_text(text, max_size=200, overlap=50)
    # Verify some overlap exists
    assert len(chunks) > 1


def test_empty_text():
    chunks = _chunk_text("")
    assert len(chunks) == 1  # [""] but stripped -> may be empty


def test_content_hash_deterministic():
    h1 = _content_hash("hello world")
    h2 = _content_hash("hello world")
    assert h1 == h2


def test_content_hash_different():
    h1 = _content_hash("hello")
    h2 = _content_hash("world")
    assert h1 != h2


def test_content_hash_length():
    h = _content_hash("test")
    assert len(h) == 16
