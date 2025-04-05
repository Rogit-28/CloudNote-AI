"""
CloudNote AI - AI Sidecar Service

Provides AI capabilities for the CloudNote collaborative knowledge base:
- Research agent (RAG-based retrieval)
- Task extraction
- Knowledge graph building
- Embeddings generation
- LLM chat completions (BYOK + local)
"""

import asyncio
from contextlib import asynccontextmanager
from typing import AsyncGenerator

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from cloudnote_ai.config import settings
from cloudnote_ai.routes import health, embeddings, chat


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan manager for startup/shutdown events."""
    # Startup
    print(f"Starting CloudNote AI sidecar on port {settings.port}")
    yield
    # Shutdown
    print("Shutting down CloudNote AI sidecar")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="CloudNote AI",
        description="AI sidecar service for CloudNote collaborative knowledge base",
        version="0.1.0",
        lifespan=lifespan,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(health.router, tags=["health"])
    app.include_router(embeddings.router, prefix="/api/v1", tags=["embeddings"])
    app.include_router(chat.router, prefix="/api/v1", tags=["chat"])

    return app


app = create_app()


def main() -> None:
    """Entry point for the application."""
    uvicorn.run(
        "cloudnote_ai.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )


if __name__ == "__main__":
    main()
