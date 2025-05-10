\"\"\"RAG (Retrieval-Augmented Generation) pipeline.\"\"\"

from __future__ import annotations

import logging
from typing import Any, AsyncIterator

from cloudnote_ai.llm.base import LLMMessage, LLMResponse, LLMStreamChunk
from cloudnote_ai.llm.registry import ProviderRegistry
from cloudnote_ai.services.search import SearchService

logger = logging.getLogger(__name__)

RAG_SYSTEM_PROMPT = \"\"\"You are CloudNote AI, a helpful assistant for a collaborative knowledge base.
You answer questions based on the user's workspace content.

When provided with context from the workspace, use it to give accurate, relevant answers.
Always cite which pages/blocks your information comes from when possible.
If the context doesn't contain enough information to answer fully, say so honestly.

Format your responses in Markdown for readability.\"\"\"

CONTEXT_TEMPLATE = \"\"\"Here is relevant context from the workspace:

{context}

---
Based on this context, please answer the following question.\"\"\"


class RAGPipeline:
    \"\"\"Retrieval-Augmented Generation pipeline.

    Combines semantic search with LLM generation to answer
    questions grounded in workspace content.
    \"\"\"

    def __init__(self) -> None:
        self.search_service = SearchService()
        self.registry = ProviderRegistry.get_instance()

    async def _build_context(
        self,
        query: str,
        workspace_id: str,
        max_chunks: int = 8,
    ) -> tuple[str, list[dict[str, Any]]]:
        \"\"\"Retrieve and format context for the LLM prompt.\"\"\"
        chunks = await self.search_service.get_context_for_rag(
            query=query,
            workspace_id=workspace_id,
            max_chunks=max_chunks,
        )

        if not chunks:
            return "", []

        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            source = f"[Page: {chunk.get('page_id', 'unknown')}]"
            context_parts.append(f"{i}. {source}\n{chunk['text']}")

        context_text = "\n\n".join(context_parts)
        return context_text, chunks

    def _build_messages(
        self,
        user_messages: list[LLMMessage],
        context: str,
    ) -> list[LLMMessage]:
        \"\"\"Build the full message list with RAG context.\"\"\"
        messages = [LLMMessage(role="system", content=RAG_SYSTEM_PROMPT)]

        if context:
            # Inject context before the last user message
            for msg in user_messages[:-1]:
                messages.append(msg)

            last_msg = user_messages[-1]
            augmented_content = CONTEXT_TEMPLATE.format(context=context) + "\n\n" + last_msg.content
            messages.append(LLMMessage(role="user", content=augmented_content))
        else:
            messages.extend(user_messages)

        return messages

    async def generate(
        self,
        messages: list[LLMMessage],
        workspace_id: str,
        provider: str | None = None,
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> tuple[LLMResponse, list[dict[str, Any]]]:
        \"\"\"Generate a RAG-augmented response.

        Returns the LLM response and the source chunks used.
        \"\"\"
        # Get the last user message for retrieval query
        user_query = ""
        for msg in reversed(messages):
            if msg.role == "user":
                user_query = msg.content
                break

        context_text, sources = await self._build_context(user_query, workspace_id)
        augmented_messages = self._build_messages(messages, context_text)

        llm = self.registry.get_provider(provider)
        response = await llm.complete(
            messages=augmented_messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        return response, sources

    async def stream(
        self,
        messages: list[LLMMessage],
        workspace_id: str,
        provider: str | None = None,
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> AsyncIterator[LLMStreamChunk]:
        \"\"\"Stream a RAG-augmented response.\"\"\"
        user_query = ""
        for msg in reversed(messages):
            if msg.role == "user":
                user_query = msg.content
                break

        context_text, _ = await self._build_context(user_query, workspace_id)
        augmented_messages = self._build_messages(messages, context_text)

        llm = self.registry.get_provider(provider)
        async for chunk in llm.stream(
            messages=augmented_messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
        ):
            yield chunk
