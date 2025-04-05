"""Application configuration using pydantic-settings."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Server
    host: str = "0.0.0.0"
    port: int = 3002
    debug: bool = False

    # Main server URL
    main_server_url: str = "http://localhost:3001"

    # Qdrant vector database
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "cloudnote_embeddings"

    # Embedding model
    embedding_model: str = "all-MiniLM-L6-v2"

    # LLM Provider settings (BYOK)
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    google_api_key: str | None = None
    openrouter_api_key: str | None = None

    # Default LLM provider
    default_llm_provider: str = "openai"
    default_llm_model: str = "gpt-4o-mini"

    # Local LLM settings
    local_llm_enabled: bool = False
    local_llm_model_path: str | None = None

    model_config = {
        "env_prefix": "CLOUDNOTE_",
        "env_file": ".env",
        "extra": "ignore",
    }


settings = Settings()
