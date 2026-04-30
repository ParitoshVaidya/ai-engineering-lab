"""
document_grader.py
------------------
Logic for grading the quality of retrieved documents and generated answers.
"""

from app.schemas.state import AgentState
from app.prompts.templates import FALLBACK_ERROR_MESSAGE
from app.prompts.grading import JUDGE_SYSTEM_PROMPT
from app.services.llm_service import llm_router


def grade_answer(state: AgentState):
    """Output Guardrail: Uses LLM to check if the generated answer is grounded in the context."""
    ans = state["answer"]

    # Simple explicit bypass if we already maxed retries
    if FALLBACK_ERROR_MESSAGE in ans:
        return {"is_valid": True}

    formatted_context = "\n\n".join(state.get("context", []))
    judge_prompt = JUDGE_SYSTEM_PROMPT.format(
        context=formatted_context, question=state["question"], answer=ans
    )

    evaluation = llm_router(judge_prompt).upper()

    if "INVALID" in evaluation:
        print(f"--- ALERT: Hallucination detected by Guardrail. Flagged Content: ---")
        print(f"'{ans}'")
        print("--- Restarting generation. ---")
        return {"is_valid": False, "error_msg": "Hallucinated unsafe answer."}

    return {"is_valid": True, "error_msg": ""}
