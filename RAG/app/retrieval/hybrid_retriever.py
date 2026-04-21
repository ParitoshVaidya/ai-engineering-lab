"""
hybrid_retriever.py
-------------------
Logic for document retrieval using hybrid search.
"""

import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.models import AgentState
from app.config import get_vector_store, DB_DIR, REJECTION_MESSAGE
from app.prompts.templates import DEFAULT_KNOWLEDGE_BASE


def get_retriever():
    """Factory for the retriever instance."""
    # Keep the fallback logic for learning purposes
    if os.environ.get("VECTOR_STORE_TYPE", "chroma").lower() == "chroma" and not os.path.exists(DB_DIR):
        print("WARNING: Persistent DB not found. Using fallback hardcoded data. Please run python pipeline/ingest.py")
        docs = RecursiveCharacterTextSplitter(chunk_size=500).create_documents([DEFAULT_KNOWLEDGE_BASE])
        vectorstore = get_vector_store()
        vectorstore.add_documents(documents=docs)
        return vectorstore.as_retriever(search_kwargs={"k": 2})
    else:
        print("Using Vector Store from dependency injection...")
        vectorstore = get_vector_store()
        return vectorstore.as_retriever(search_kwargs={"k": 2})


# Initialize retriever
_retriever = get_retriever()


def retrieve(state: AgentState):
    """Retrieves relevant documents from the vector store."""
    docs = _retriever.invoke(state['question'])
    
    # Fallback: If no documents found, mark as out of scope early
    if not docs:
        print("--- ALERT: No relevant documents found. Categorizing as OUT OF SCOPE. ---")
        return {
            "context": [],
            "answer": REJECTION_MESSAGE,
            "is_valid": True
        }
        
    return {"context": [d.page_content for d in docs]}
