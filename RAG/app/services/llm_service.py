"""
llm_service.py
--------------
Service layer for LLM interactions.
"""

from app.config import get_agent_llm, get_router_llm

# Singleton model instances
_llm_agent = get_agent_llm()
_llm_router = get_router_llm()


def llm_agent(prompt: str) -> str:
    """Invoke the main agent LLM for answer generation."""
    response = _llm_agent.invoke(prompt)
    return response.content


def llm_router(prompt: str) -> str:
    """Invoke the router LLM."""
    response = _llm_router.invoke(prompt)
    return response.content.strip()
