\"\"\"Research agent with multi-step retrieval and synthesis.

The research agent performs iterative search-and-refine cycles to
answer complex questions that may require information from multiple
parts of a workspace.
\"\"\"

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from cloudnote_ai.llm.base import LLMMessage, LLMResponse
from cloudnote_ai.llm.registry import ProviderRegistry
from cloudnote_ai.services.search import SearchService

logger = logging.getLogger(__name__)

MAX_RETRIEVAL_STEPS = 3
CHUNKS_PER_STEP = 5

RESEARCH_SYSTEM_PROMPT = \"\"\"You are a research assistant for CloudNote, a collaborative knowledge base.
Your task is to thoroughly answer questions by searching through workspace content.

When you need more information, output a JSON block like:
```json
{"action": "search", "query": "your refined search query"}
```

When you have enough information to answer, provide your final answer directly.
Always cite your sources with [Page: <page_id>] references.\"\"\"

SYNTHESIS_PROMPT = \"\"\"Based on all the information gathered, provide a comprehensive answer.

Retrieved context:
{context}

Original question: {question}

Provide a well-structured answer in Markdown. Cite sources using [Page: <id>] notation.\"\"\"


@dataclass
class ResearchStep:
    \"\"\"A single step in the research process.\"\"\"
    query: str
    results: list[dict[str, Any]] = field(default_factory=list)
    analysis: str = ""


@dataclass
class ResearchResult:
    \"\"\"Final result of a research session.\"\"\"
    answer: str
    steps: list[ResearchStep]
    sources: list[dict[str, Any]]
    model: str
    provider: str


class ResearchAgent:
    \"\"\"Multi-step research agent that iteratively retrieves and synthesizes.\"\"\"

    def __init__(self) -> None:
        self.search_service = SearchService()
        self.registry = ProviderRegistry.get_instance()

    async def research(
        self,
        question: str,
        workspace_id: str,
        provider: str | None = None,
        model: str | None = None,
        max_steps: int = MAX_RETRIEVAL_STEPS,
    ) -> ResearchResult:
        \"\"\"Execute a multi-step research process.

        1. Initial broad search
        2. Analyze results, identify gaps
        3. Targeted follow-up searches
        4. Synthesize final answer
        \"\"\"
        steps: list[ResearchStep] = []
        all_sources: list[dict[str, Any]] = []
        accumulated_context: list[str] = []

        # Step 1: Initial search
        initial_step = ResearchStep(query=question)
        initial_results = await self.search_service.search(
            query=question,
            workspace_id=workspace_id,
            limit=CHUNKS_PER_STEP,
            threshold=0.4,
        )
        initial_step.results = initial_results
        all_sources.extend(initial_results)

        for r in initial_results:
            accumulated_context.append(f"[Page: {r.get('page_id', '?')}] {r.get('text', '')}")

        steps.append(initial_step)

        # Steps 2+: Iterative refinement
        llm = self.registry.get_provider(provider)

        for step_num in range(1, max_steps):
            # Ask LLM if we need more info
            analysis_messages = [
                LLMMessage(role="system", content=RESEARCH_SYSTEM_PROMPT),
                LLMMessage(
                    role="user",
                    content=(
                        f"Question: {question}\n\n"
                        f"Information gathered so far:\n"
                        + "\n".join(accumulated_context)
                        + "\n\nDo you need to search for more information, "
                        "or can you answer the question? "
                        "If you need more info, output a search action JSON."
                    ),
                ),
            ]

            analysis = await llm.complete(
                messages=analysis_messages,
                model=model,
                temperature=0.3,
                max_tokens=512,
            )

            # Check if LLM wants to search more
            import json as json_mod
            analysis_text = analysis.content
            search_query = None

            if '{"action": "search"' in analysis_text:
                try:
                    start = analysis_text.index('{"action"')
                    end = analysis_text.index("}", start) + 1
                    action = json_mod.loads(analysis_text[start:end])
                    search_query = action.get("query")
                except (ValueError, json_mod.JSONDecodeError):
                    pass

            if not search_query:
                # LLM has enough info
                break

            # Execute follow-up search
            follow_up = ResearchStep(query=search_query)
            results = await self.search_service.search(
                query=search_query,
                workspace_id=workspace_id,
                limit=CHUNKS_PER_STEP,
                threshold=0.4,
            )
            follow_up.results = results
            follow_up.analysis = analysis_text
            all_sources.extend(results)

            for r in results:
                ctx = f"[Page: {r.get('page_id', '?')}] {r.get('text', '')}"
                if ctx not in accumulated_context:
                    accumulated_context.append(ctx)

            steps.append(follow_up)

        # Final synthesis
        context_text = "\n\n".join(accumulated_context)
        synthesis_messages = [
            LLMMessage(role="system", content=RESEARCH_SYSTEM_PROMPT),
            LLMMessage(
                role="user",
                content=SYNTHESIS_PROMPT.format(context=context_text, question=question),
            ),
        ]

        final_response = await llm.complete(
            messages=synthesis_messages,
            model=model,
            temperature=0.5,
            max_tokens=2048,
        )

        # Deduplicate sources by page_id
        seen_pages: set[str] = set()
        unique_sources = []
        for s in all_sources:
            pid = s.get("page_id", "")
            if pid and pid not in seen_pages:
                seen_pages.add(pid)
                unique_sources.append(s)

        return ResearchResult(
            answer=final_response.content,
            steps=steps,
            sources=unique_sources,
            model=final_response.model,
            provider=final_response.provider,
        )
