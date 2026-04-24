"""
hybrid_retriever.py
-------------------
Logic for document retrieval using hybrid search (Vector + BM25) and reranking.
"""

import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.retrievers import BM25Retriever
from langchain_classic.retrievers import EnsembleRetriever, ContextualCompressionRetriever
from langchain_community.document_compressors.flashrank_rerank import FlashrankRerank
from app.models import AgentState
from app.config import get_vector_store, DB_DIR, REJECTION_MESSAGE
from app.prompts.templates import DEFAULT_KNOWLEDGE_BASE

# --- OLD CODE FOR REFERENCE (Commented Out) ---
# def get_retriever():
#     """Factory for the retriever instance."""
#     # Keep the fallback logic for learning purposes
#     if os.environ.get("VECTOR_STORE_TYPE", "chroma").lower() == "chroma" and not os.path.exists(DB_DIR):
#         print("WARNING: Persistent DB not found. Using fallback hardcoded data. Please run python pipeline/ingest.py")
#         docs = RecursiveCharacterTextSplitter(chunk_size=500).create_documents([DEFAULT_KNOWLEDGE_BASE])
#         vectorstore = get_vector_store()
#         vectorstore.add_documents(documents=docs)
#         return vectorstore.as_retriever(search_kwargs={"k": 2})
#     else:
#         print("Using Vector Store from dependency injection...")
#         vectorstore = get_vector_store()
#         return vectorstore.as_retriever(search_kwargs={"k": 2})
# 
# # Initialize retriever
# _retriever = get_retriever()
# --- END OLD CODE ---

def get_hybrid_rerank_retriever():
    """
    Creates a Hybrid Retriever (Vector + BM25) with FlashRank Reranking.
    """
    vectorstore = get_vector_store()
    
    # 1. Fallback / Initialization logic
    if os.environ.get("VECTOR_STORE_TYPE", "chroma").lower() == "chroma" and not os.path.exists(DB_DIR):
        print("WARNING: Persistent DB not found. Initializing with fallback data...")
        docs = RecursiveCharacterTextSplitter(chunk_size=500).create_documents([DEFAULT_KNOWLEDGE_BASE])
        vectorstore.add_documents(documents=docs)
    
    # 2. Get all documents for BM25 (Sparse) retrieval
    # Chroma's .get() returns all documents if no IDs are specified
    print("Initializing BM25 retriever from vector store documents...")
    all_docs_data = vectorstore.get()
    
    # If the vector store is empty, BM25 won't have anything to search.
    # We should handle this gracefully.
    if not all_docs_data or not all_docs_data.get('documents'):
        print("WARNING: Vector store is empty. No documents for BM25.")
        # Fallback to just vector retriever if empty
        return vectorstore.as_retriever(search_kwargs={"k": 5})

    # Reconstruct LangChain Documents for BM25
    from langchain_core.documents import Document
    all_docs = [
        Document(page_content=text, metadata=meta) 
        for text, meta in zip(all_docs_data['documents'], all_docs_data['metadatas'])
    ]
    
    bm25_retriever = BM25Retriever.from_documents(all_docs)
    bm25_retriever.k = 5  # Retrieve top 5 from BM25
    
    # 3. Create Vector (Dense) retriever
    vector_retriever = vectorstore.as_retriever(search_kwargs={"k": 5})
    
    # 4. Create Ensemble Retriever
    print("Creating Ensemble Retriever (Hybrid Search)...")
    ensemble_retriever = EnsembleRetriever(
        retrievers=[bm25_retriever, vector_retriever],
        weights=[0.5, 0.5]
    )
    
    # 5. Add Reranking Layer (FlashRank)
    print("Adding FlashRank Reranker...")
    # This will download the model (approx 15MB) on first run
    compressor = FlashrankRerank(model="ms-marco-TinyBERT-L-2-v2") 
    
    compression_retriever = ContextualCompressionRetriever(
        base_compressor=compressor, 
        base_retriever=ensemble_retriever
    )
    
    return compression_retriever

# Initialize the new hybrid retriever
_retriever = get_hybrid_rerank_retriever()


def retrieve(state: AgentState):
    """Retrieves relevant documents using hybrid search and reranking."""
    print(f"--- RETRIEVING: {state['question']} ---")
    docs = _retriever.invoke(state['question'])
    
    # Fallback: If no documents found, mark as out of scope early
    if not docs:
        print("--- ALERT: No relevant documents found after Hybrid Search + Reranking. ---")
        return {
            "context": [],
            "answer": REJECTION_MESSAGE,
            "is_valid": True
        }
    
    print(f"--- RETRIEVED {len(docs)} documents. ---")
    return {"context": [d.page_content for d in docs]}
