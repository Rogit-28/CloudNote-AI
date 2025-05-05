\"\"\"Embedding service using sentence-transformers.\"\"\"

from __future__ import annotations

import logging
from functools import lru_cache
from typing import TYPE_CHECKING

import numpy as np
from sentence_transformers import SentenceTransformer

from cloudnote_ai.config import settings

if TYPE_CHECKING:
    pass

logger = logging.getLogger(__name__)


class EmbeddingService:
    \"\"\"Manages text embedding generation via sentence-transformers.\"\"\"

    _instance: EmbeddingService | None = None

    def __init__(self, model_name: str | None = None) -> None:
        self.model_name = model_name or settings.embedding_model
        self._model: SentenceTransformer | None = None

    @classmethod
    def get_instance(cls) -> EmbeddingService:
        \"\"\"Get or create singleton instance.\"\"\"
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @property
    def model(self) -> SentenceTransformer:
        \"\"\"Lazy-load the embedding model.\"\"\"
        if self._model is None:
            logger.info("Loading embedding model: %s", self.model_name)
            self._model = SentenceTransformer(self.model_name)
            logger.info("Model loaded. Dimension: %d", self.dimensions)
        return self._model

    @property
    def dimensions(self) -> int:
        \"\"\"Get embedding dimensionality.\"\"\"
        return self.model.get_sentence_embedding_dimension()  # type: ignore[return-value]

    def embed_text(self, text: str) -> list[float]:
        \"\"\"Generate embedding for a single text.\"\"\"
        embedding = self.model.encode(text, normalize_embeddings=True)
        return embedding.tolist()

    def embed_batch(self, texts: list[str], batch_size: int = 32) -> list[list[float]]:
        \"\"\"Generate embeddings for a batch of texts.\"\"\"
        if not texts:
            return []
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return embeddings.tolist()

    def similarity(self, text_a: str, text_b: str) -> float:
        \"\"\"Compute cosine similarity between two texts.\"\"\"
        emb_a = np.array(self.embed_text(text_a))
        emb_b = np.array(self.embed_text(text_b))
        return float(np.dot(emb_a, emb_b) / (np.linalg.norm(emb_a) * np.linalg.norm(emb_b)))
