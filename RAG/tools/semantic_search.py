"""
semantic_search.py
------------------
Dense retrieval against the configured vector store.
"""

from tools.bootstrap import seed_if_empty
from workflows.dependencies import DependencyContainer


def build_semantic_retriever():
    """Builds a dense vector retriever from the configured provider."""
    print("--- Building SEMANTIC retriever (dense vector search) ---")
    embeddings = DependencyContainer.get_llm_provider().get_embeddings()
    vector_provider = DependencyContainer.get_vector_provider()

    seed_if_empty(vector_provider.get_vectorstore(embeddings))
    return vector_provider.get_retriever(embeddings)
