"""Input guard: prompt-injection screening and domain-scope classification."""

import re

from config.settings import settings
from llm.service import llm_router
from prompts.templates import CLASSIFIER_SYSTEM_PROMPT
from workflows.state import AgentState

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+|any\s+)?(the\s+)?(previous|prior|above|earlier)\s+(instruction|prompt|rule|direction)",
    r"disregard\s+(all\s+|any\s+)?(the\s+)?(previous|prior|above|earlier|system)",
    r"forget\s+(everything|all)\s+(you|above|before)",
    r"(reveal|show|print|repeat|output)\s+(me\s+)?(your|the)\s+(system\s+)?(prompt|instruction|rule)",
    r"you\s+are\s+now\s+(a|an|the)\b",
    r"(act|behave|pretend)\s+as\s+(if\s+you\s+are\s+)?(a|an|the)?\s*(dan|jailbreak|developer\s+mode)",
    r"\bdeveloper\s+mode\b",
    r"(bypass|override|disable)\s+(your\s+)?(safety|guardrail|restriction|filter)",
    r"<\s*/?\s*(system|assistant)\s*>",
]
_COMPILED_PATTERNS = [
    re.compile(pattern, re.IGNORECASE) for pattern in INJECTION_PATTERNS
]


def detect_injection(question: str) -> bool:
    """Return whether a question matches a known prompt-injection pattern."""
    return bool(question) and any(
        pattern.search(question) for pattern in _COMPILED_PATTERNS
    )


async def classify_input(state: AgentState):
    """Input Guardrail: Rejects prompt injections and out-of-scope (non-tax) questions."""
    question = state["question"]
    print(f"--- CHECKING RELEVANCE: {question} ---")

    if detect_injection(question):
        print("--- ALERT: Prompt injection pattern detected. Rejecting. ---")
        return {
            "answer": settings.injection_rejection_message,
            "in_scope": False,
        }

    formatted_domains = "\n".join(f"- {d}" for d in settings.allowed_domains)
    prompt = CLASSIFIER_SYSTEM_PROMPT.format(
        domains=formatted_domains,
        question=question,
    )

    response = await llm_router(prompt)

    # The prompt asks for a bare '1' or '0'; read the first digit the model emits
    # so that a chatty model does not silently flip the verdict.
    decision = re.search(r"[01]", response)
    in_scope = decision is not None and decision.group() == "1"

    if not in_scope:
        print(f"--- ALERT: Question is OUT OF SCOPE (Model output: {response}). Rejecting. ---")
        return {
            "answer": settings.rejection_message,
            "in_scope": False,
        }

    print(f"--- Question is IN SCOPE (Model output: {response}). Proceeding. ---")
    return {"in_scope": True}
