"""Answer generator: produces a response from retrieved context only."""

from llm.service import llm_agent
from prompts.templates import AGENT_SYSTEM_PROMPT, FALLBACK_ERROR_MESSAGE
from workflows.state import AgentState

MAX_GENERATION_ATTEMPTS = 3


async def generate_answer(state: AgentState):
    """Generate an answer from retrieved context, with a bounded retry count."""
    retry_count = state.get("retry_count", 0)
    if retry_count >= MAX_GENERATION_ATTEMPTS:
        return {
            "answer": FALLBACK_ERROR_MESSAGE,
            "is_valid": True,
        }

    prompt = AGENT_SYSTEM_PROMPT.format(
        context="\n\n".join(state.get("context", [])),
        question=state["question"],
    )
    return {
        "answer": await llm_agent(prompt),
        "retry_count": retry_count + 1,
    }
