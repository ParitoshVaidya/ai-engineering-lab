"""
semantic_retriever.py
---------------------
"""
from app.schemas.state import AgentState
from app.core.dependencies import DependencyContainer
from app.core.settings import settings

REJECTION_MESSAGE = settings.rejection_message

def get_semantic_retriever():
    """Factory for a semantic vector retriever."""
    llm_provider = DependencyContainer.get_llm_provider()
    embeddings = llm_provider.get_embeddings()
    vector_provider = DependencyContainer.get_vector_provider()
    return vector_provider.get_retriever(embeddings)

# Initialize retriever
_retriever = get_semantic_retriever()

def retrieve(state: AgentState):
    """Retrieves documents using semantic vector search."""
    print(f"--- SEMANTIC RETRIEVING: {state['question']} ---")
    docs = _retriever.invoke(state['question'])
    
    if not docs:
        print("--- ALERT: No relevant documents found. ---")
        return {
            "context": [],
            "answer": REJECTION_MESSAGE,
            "is_valid": True
        }
    
    print(f"--- RETRIEVED {len(docs)} documents. ---")
    return {"context": [d.page_content for d in docs]}
