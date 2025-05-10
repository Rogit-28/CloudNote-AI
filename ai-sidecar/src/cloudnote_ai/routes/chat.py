\"\"\"Chat completion endpoints for LLM interactions.\"\"\"

from __future__ import annotations

import json
import logging
from enum import Enum
from typing import Any

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from cloudnote_ai.llm.base import LLMMessage
from cloudnote_ai.llm.registry import ProviderRegistry
from cloudnote_ai.services.rag import RAGPipeline

logger = logging.getLogger(__name__)
router = APIRouter()


class LLMProvider(str, Enum):
    \"\"\"Supported LLM providers.\"\"\"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    OPENROUTER = "openrouter"
    LOCAL = "local"


class Message(BaseModel):
    \"\"\"A chat message.\"\"\"
    role: str
    content: str


class ChatRequest(BaseModel):
    \"\"\"Request for chat completion.\"\"\"
    messages: list[Message]
    provider: LLMProvider | None = None
    model: str | None = None
    temperature: float = 0.7
    max_tokens: int = 2048
    stream: bool = False
    workspace_id: str | None = None
    use_rag: bool = False


class ChatResponse(BaseModel):
    \"\"\"Response from chat completion.\"\"\"
    message: Message
    provider: str
    model: str
    usage: dict[str, int] | None = None
    sources: list[dict[str, Any]] | None = None


class AgentRequest(BaseModel):
    \"\"\"Request for AI agent execution.\"\"\"
    agent_type: str
    input: str
    workspace_id: str
    context: dict[str, Any] | None = None


class AgentResponse(BaseModel):
    \"\"\"Response from AI agent.\"\"\"
    agent_type: str
    result: dict[str, Any]
    sources: list[str] | None = None


@router.post("/chat/completions")
async def chat_completion(request: ChatRequest) -> ChatResponse | StreamingResponse:
    \"\"\"Generate a chat completion using the specified LLM provider.\"\"\"
    provider_name = request.provider.value if request.provider else None

    llm_messages = [LLMMessage(role=m.role, content=m.content) for m in request.messages]

    try:
        if request.use_rag and request.workspace_id:
            return await _rag_completion(request, llm_messages, provider_name)

        if request.stream:
            return await _stream_completion(request, llm_messages, provider_name)

        return await _standard_completion(request, llm_messages, provider_name)

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        logger.error("Chat completion failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Chat completion failed: {e}") from e


async def _standard_completion(
    request: ChatRequest,
    messages: list[LLMMessage],
    provider_name: str | None,
) -> ChatResponse:
    \"\"\"Handle standard (non-RAG, non-streaming) completion.\"\"\"
    registry = ProviderRegistry.get_instance()
    provider = registry.get_provider(provider_name)

    response = await provider.complete(
        messages=messages,
        model=request.model,
        temperature=request.temperature,
        max_tokens=request.max_tokens,
    )

    return ChatResponse(
        message=Message(role="assistant", content=response.content),
        provider=response.provider,
        model=response.model,
        usage=response.usage,
    )


async def _rag_completion(
    request: ChatRequest,
    messages: list[LLMMessage],
    provider_name: str | None,
) -> ChatResponse | StreamingResponse:
    \"\"\"Handle RAG-augmented completion.\"\"\"
    pipeline = RAGPipeline()

    if request.stream:
        async def rag_stream():
            async for chunk in pipeline.stream(
                messages=messages,
                workspace_id=request.workspace_id or "",
                provider=provider_name,
                model=request.model,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
            ):
                data = {"content": chunk.content, "done": chunk.done}
                yield f"data: {json.dumps(data)}\n\n"

        return StreamingResponse(rag_stream(), media_type="text/event-stream")

    response, sources = await pipeline.generate(
        messages=messages,
        workspace_id=request.workspace_id or "",
        provider=provider_name,
        model=request.model,
        temperature=request.temperature,
        max_tokens=request.max_tokens,
    )

    return ChatResponse(
        message=Message(role="assistant", content=response.content),
        provider=response.provider,
        model=response.model,
        usage=response.usage,
        sources=[{"page_id": s.get("page_id", ""), "text": s.get("text", "")} for s in sources],
    )


async def _stream_completion(
    request: ChatRequest,
    messages: list[LLMMessage],
    provider_name: str | None,
) -> StreamingResponse:
    \"\"\"Handle streaming completion via SSE.\"\"\"
    registry = ProviderRegistry.get_instance()
    provider = registry.get_provider(provider_name)

    async def event_stream():
        async for chunk in provider.stream(
            messages=messages,
            model=request.model,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
        ):
            data = {
                "content": chunk.content,
                "done": chunk.done,
                "model": chunk.model,
                "provider": chunk.provider,
            }
            yield f"data: {json.dumps(data)}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.get("/providers")
async def list_providers() -> list[dict[str, Any]]:
    \"\"\"List available LLM providers and their status.\"\"\"
    registry = ProviderRegistry.get_instance()
    return registry.list_providers()


@router.post("/agents/run", response_model=AgentResponse)
async def run_agent(request: AgentRequest) -> AgentResponse:
    \"\"\"Run an AI agent (research, task extraction, knowledge graph).\"\"\"
    valid_agents = ["research", "task_extraction", "knowledge_graph"]

    if request.agent_type not in valid_agents:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid agent type. Must be one of: {valid_agents}",
        )

    return AgentResponse(
        agent_type=request.agent_type,
        result={"status": "not_implemented", "message": "Agent not yet implemented"},
        sources=None,
    )
