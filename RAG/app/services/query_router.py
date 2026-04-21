"""
query_router.py
---------------
Logic for routing and classifying user queries.
"""

from app.models import AgentState
from app.config import ALLOWED_DOMAINS, REJECTION_MESSAGE
from app.prompts.templates import CLASSIFIER_SYSTEM_PROMPT
from app.services.llm_service import llm_router


def classify_input(state: AgentState):
    """Input Guardrail: Classifies if the question is in-scope (GST/Tax)."""
    print(f"--- CHECKING RELEVANCE: {state['question']} ---")
    
    formatted_domains = "\n".join([f"- {d}" for d in ALLOWED_DOMAINS])
    prompt = CLASSIFIER_SYSTEM_PROMPT.format(
        domains=formatted_domains,
        question=state['question']
    )
    
    response = llm_router(prompt)
    
    # Check for rejection digit '0'
    if "0" in response:
        print(f"--- ALERT: Question is OUT OF SCOPE (Model output: {response}). Rejecting. ---")
        return {
            "answer": REJECTION_MESSAGE,
            "is_valid": True 
        }
    
    print(f"--- Question is IN SCOPE (Model output: {response}). Proceeding. ---")
    return {"is_valid": False}
