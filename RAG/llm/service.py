"""LLM invoke helpers shared by graph nodes."""

from workflows.dependencies import DependencyContainer

_provider = DependencyContainer.get_llm_provider()
_llm_agent = _provider.get_agent_llm()
_llm_router = _provider.get_router_llm()


async def llm_agent(prompt: str) -> str:
    """Invoke the generation model without blocking the application loop."""
    response = await _llm_agent.ainvoke(prompt)
    return response.content


async def llm_router(prompt: str) -> str:
    """Invoke the routing and grading model."""
    response = await _llm_router.ainvoke(prompt)
    return response.content.strip()
