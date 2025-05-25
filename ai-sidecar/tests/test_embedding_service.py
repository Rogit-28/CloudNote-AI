\"\"\"Tests for embedding service (unit tests with mocking).\"\"\"

import pytest
from unittest.mock import MagicMock, patch

from cloudnote_ai.services.embedding_service import EmbeddingService


@pytest.fixture(autouse=True)
def reset_singleton():
    \"\"\"Reset singleton between tests.\"\"\"
    EmbeddingService._instance = None
    yield
    EmbeddingService._instance = None


def test_singleton_pattern():
    with patch("cloudnote_ai.services.embedding_service.SentenceTransformer"):
        a = EmbeddingService.get_instance()
        b = EmbeddingService.get_instance()
        assert a is b


def test_embed_text_returns_list():
    import numpy as np

    mock_model = MagicMock()
    mock_model.encode.return_value = np.array([0.1, 0.2, 0.3])
    mock_model.get_sentence_embedding_dimension.return_value = 3

    service = EmbeddingService()
    service._model = mock_model

    result = service.embed_text("hello world")
    assert isinstance(result, list)
    assert len(result) == 3
    mock_model.encode.assert_called_once()


def test_embed_batch_returns_list_of_lists():
    import numpy as np

    mock_model = MagicMock()
    mock_model.encode.return_value = np.array([[0.1, 0.2], [0.3, 0.4]])
    mock_model.get_sentence_embedding_dimension.return_value = 2

    service = EmbeddingService()
    service._model = mock_model

    result = service.embed_batch(["hello", "world"])
    assert isinstance(result, list)
    assert len(result) == 2
    assert all(isinstance(r, list) for r in result)


def test_embed_batch_empty():
    service = EmbeddingService()
    result = service.embed_batch([])
    assert result == []
