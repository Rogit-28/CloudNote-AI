"""Chat completion endpoints for LLM interactions."""

from enum import Enum
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel


router = APIRouter()


class LLMProvider(str, Enum):
    """Supported LLM providers."""

    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    OPENROUTER = "openrouter"
    LOCAL = "local"


class Message(BaseModel):
    """A chat message."""

    role: str  # "system", "user", "assistant"
    content: str


class ChatRequest(BaseModel):
    """Request for chat completion."""

    messages: list[Message]
    provider: LLMProvider | None = None
    model: str | None = None
    temperature: float = 0.7
    max_tokens: int = 2048
    stream: bool = False

    # RAG context
    workspace_id: str | None = None
    use_rag: bool = False


class ChatResponse(BaseModel):
    """Response from chat completion."""

    message: Message
    provider: str
    model: str
    usage: dict | None = None


class AgentRequest(BaseModel):
    """Request for AI agent execution."""

    agent_type: str  # "research", "task_extraction", "knowledge_graph"
    input: str
    workspace_id: str
    context: dict | None = None


class AgentResponse(BaseModel):
    """Response from AI agent."""

    agent_type: str
    result: dict
    sources: list[str] | None = None


@router.post("/chat/completions", response_model=ChatResponse)
async def chat_completion(request: ChatRequest) -> ChatResponse:
    """Generate a chat completion using the specified LLM provider."""
    # TODO: Implement with actual LLM providers
    # For now, return a placeholder response

    provider = request.provider or LLMProvider.OPENAI
    model = request.model or "gpt-4o-mini"

    return ChatResponse(
        message=Message(
            role="assistant",
            content="This is a placeholder response. LLM integration not yet implemented.",
        ),
        provider=provider.value,
        model=model,
        usage={
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        },
    )


@router.post("/agents/run", response_model=AgentResponse)
async def run_agent(request: AgentRequest) -> AgentResponse:
    """Run an AI agent (research, task extraction, knowledge graph)."""
    # TODO: Implement agents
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
