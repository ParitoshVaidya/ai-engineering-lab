"""
llm_service.py
--------------
Service layer for LLM interactions.
"""

from app.core.dependencies import DependencyContainer

# Initialize LLMs via the new Dependency Injection Container
_provider = DependencyContainer.get_llm_provider()

_llm_agent = _provider.get_agent_llm()
_llm_router = _provider.get_router_llm()


def llm_agent(prompt: str) -> str:
    """Invoke the main agent LLM for answer generation."""
    response = _llm_agent.invoke(prompt)
    return response.content


def llm_router(prompt: str) -> str:
    """Invoke the router LLM."""
    response = _llm_router.invoke(prompt)
    return response.content.strip()
