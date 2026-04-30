"""
query_router.py
---------------
Logic for routing and classifying user queries.
"""

from app.schemas.state import AgentState
from app.core.settings import settings
from app.services.llm_service import llm_router


def classify_input(state: AgentState):
    """Input Guardrail: Classifies if the question is in-scope (GST/Tax)."""
    print(f"--- CHECKING RELEVANCE: {state['question']} ---")
    
    domains_str = ", ".join(settings.allowed_domains)
    prompt = f"Is this question about {domains_str}? Question: {state['question']}. Answer YES or NO."
    
    response = llm_router(prompt).strip().upper()
    
    # Check for rejection
    if "YES" not in response:
        print(f"--- ALERT: Question is OUT OF SCOPE (Model output: {response}). Rejecting. ---")
        return {
            "answer": settings.rejection_message,
            "is_valid": True 
        }
    
    print(f"--- Question is IN SCOPE (Model output: {response}). Proceeding. ---")
    return {"is_valid": False}
