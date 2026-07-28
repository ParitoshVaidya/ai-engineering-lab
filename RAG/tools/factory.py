"""
factory.py
----------
Selects the retrieval strategy from RETRIEVAL_MODE and exposes the graph retrieve node.
"""

from config.settings import settings
from workflows.state import AgentState

_RETRIEVAL_MODES = ("semantic", "hybrid")

_retriever = None


def build_retriever():
    """Builds the retriever for the configured RETRIEVAL_MODE."""
    mode = settings.retrieval_mode.lower()
    if mode not in _RETRIEVAL_MODES:
        raise ValueError(
            f"Unsupported RETRIEVAL_MODE '{settings.retrieval_mode}'. "
            f"Choose one of: {', '.join(_RETRIEVAL_MODES)}."
        )

    # Imported lazily so the unused strategy never loads its dependencies.
    if mode == "hybrid":
        from tools.hybrid_search import build_hybrid_retriever

        return build_hybrid_retriever()

    from tools.semantic_search import build_semantic_retriever

    return build_semantic_retriever()


def get_retriever():
    """Returns the process-wide retriever, building it on first use."""
    global _retriever
    if _retriever is None:
        _retriever = build_retriever()
    return _retriever


async def retrieve(state: AgentState):
    """Retrieves the context chunks for the question using the configured strategy."""
    print(f"--- RETRIEVING ({settings.retrieval_mode}): {state['question']} ---")
    docs = await get_retriever().ainvoke(state["question"])

    if not docs:
        print("--- ALERT: No relevant documents found. ---")
        return {"context": [], "answer": settings.rejection_message}

    print(f"--- RETRIEVED {len(docs)} documents. ---")
    return {"context": [d.page_content for d in docs]}
