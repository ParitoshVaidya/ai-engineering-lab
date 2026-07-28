"""Application entry point shared by API, UI, CLI, and evaluation."""

from uuid import uuid4

from workflows.dependencies import get_semantic_cache
from prompts.templates import FALLBACK_ERROR_MESSAGE
from workflows.rag import graph
from workflows.state import AgentState


async def run_flow(
    question: str,
    thread_id: str | None = None,
) -> AgentState:
    """Run the RAG workflow with semantic caching and checkpoint isolation."""
    normalized_question = question.strip()
    if not normalized_question:
        raise ValueError("question must not be empty")

    cache = get_semantic_cache()
    cached_result = await cache.get(normalized_question)
    if cached_result:
        return cached_result

    config = {
        "configurable": {
            "thread_id": thread_id or str(uuid4()),
        }
    }
    result = await graph.ainvoke(
        {
            "question": normalized_question,
            "retry_count": 0,
        },
        config=config,
    )

    answer = result.get("answer", "")
    if (
        answer
        and result.get("in_scope")
        and result.get("is_valid")
        and result.get("context")
        and FALLBACK_ERROR_MESSAGE not in answer
    ):
        await cache.set(normalized_question, result)

    return result
