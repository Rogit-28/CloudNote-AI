\"\"\"
CloudNote AI - AI Sidecar Service

Provides AI capabilities for the CloudNote collaborative knowledge base:
- Research agent (RAG-based retrieval)
- Task extraction (pattern + LLM)
- Knowledge graph building & querying
- Embeddings generation
- LLM chat completions (BYOK — OpenAI, Anthropic, Google, OpenRouter)
- Usage tracking
\"\"\"

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from cloudnote_ai.config import settings
from cloudnote_ai.routes import (
    health, embeddings, chat, indexing, agents, tasks, graph, providers,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    \"\"\"Application lifespan manager for startup/shutdown events.\"\"\"
    logger.info("Starting CloudNote AI sidecar on port %d", settings.port)

    # Initialize Qdrant collections
    try:
        from cloudnote_ai.services.qdrant_client import QdrantService
        qdrant = QdrantService.get_instance()
        await qdrant.ensure_collections()
        logger.info("Qdrant collections initialized")
    except Exception as e:
        logger.warning("Failed to connect to Qdrant (will retry on first use): %s", e)

    # Pre-load embedding model
    try:
        from cloudnote_ai.services.embedding_service import EmbeddingService
        EmbeddingService.get_instance()
        logger.info("Embedding service initialized")
    except Exception as e:
        logger.warning("Failed to pre-load embedding model: %s", e)

    # Log available LLM providers
    from cloudnote_ai.llm.registry import ProviderRegistry
    registry = ProviderRegistry.get_instance()
    available = registry.available_providers
    logger.info("Available LLM providers: %s", available if available else "(none configured)")

    yield

    logger.info("Shutting down CloudNote AI sidecar")


def create_app() -> FastAPI:
    \"\"\"Create and configure the FastAPI application.\"\"\"
    app = FastAPI(
        title="CloudNote AI",
        description="AI sidecar service for CloudNote collaborative knowledge base",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router, tags=["health"])
    app.include_router(embeddings.router, prefix="/api/v1", tags=["embeddings"])
    app.include_router(chat.router, prefix="/api/v1", tags=["chat"])
    app.include_router(indexing.router, prefix="/api/v1", tags=["indexing"])
    app.include_router(agents.router, prefix="/api/v1", tags=["agents"])
    app.include_router(tasks.router, prefix="/api/v1", tags=["tasks"])
    app.include_router(graph.router, prefix="/api/v1", tags=["graph"])
    app.include_router(providers.router, prefix="/api/v1", tags=["providers"])

    return app


app = create_app()


def main() -> None:
    \"\"\"Entry point for the application.\"\"\"
    uvicorn.run(
        "cloudnote_ai.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )


if __name__ == "__main__":
    main()
