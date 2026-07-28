"""Answer grader: checks whether a generated answer is grounded in context."""

from llm.service import llm_router
from prompts.grading import JUDGE_SYSTEM_PROMPT
from prompts.templates import FALLBACK_ERROR_MESSAGE
from workflows.state import AgentState


async def grade_answer(state: AgentState):
    """Output Guardrail: Uses LLM to check if the generated answer is grounded in the context."""
    ans = state["answer"]

    # Simple explicit bypass if we already maxed retries
    if FALLBACK_ERROR_MESSAGE in ans:
        return {"is_valid": True}

    formatted_context = "\n\n".join(state.get("context", []))
    judge_prompt = JUDGE_SYSTEM_PROMPT.format(
        context=formatted_context, question=state["question"], answer=ans
    )

    evaluation = (await llm_router(judge_prompt)).upper()

    if "INVALID" in evaluation:
        print(f"--- ALERT: Hallucination detected by Guardrail. Flagged Content: ---")
        print(f"'{ans}'")
        print("--- Restarting generation. ---")
        return {"is_valid": False, "error_msg": "Hallucinated unsafe answer."}

    return {"is_valid": True, "error_msg": ""}
