"""
chunking.py
-----------
Modular chunking strategies for the RAG pipeline.
"""

import sys
from langchain_text_splitters import RecursiveCharacterTextSplitter

class SafeSemanticChunker:
    """
    Wrapper to ensure semantic chunks do not exceed a safety threshold.
    """
    def __init__(self, semantic_splitter, max_chars=4000):
        self.semantic_splitter = semantic_splitter
        self.recursive_fallback = RecursiveCharacterTextSplitter(chunk_size=max_chars, chunk_overlap=200)
        self.max_chars = max_chars

    def split_documents(self, documents):
        semantic_docs = self.semantic_splitter.split_documents(documents)
        final_docs = []
        for doc in semantic_docs:
            if len(doc.page_content) > self.max_chars:
                # Fallback to recursive splitting for oversized semantic chunks
                final_docs.extend(self.recursive_fallback.split_documents([doc]))
            else:
                final_docs.append(doc)
        return final_docs

def get_splitter(strategy: str, embeddings=None):
    """
    Factory-like helper to return the selected text splitter.
    """
    if strategy == "recursive":
        return RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    
    elif strategy == "semantic":
        try:
            from langchain_experimental.text_splitter import SemanticChunker
            semantic = SemanticChunker(
                embeddings, 
                breakpoint_threshold_type="percentile",
                breakpoint_threshold_amount=90.0
            )
            # Wrap in safety check to avoid context length errors in Ollama
            return SafeSemanticChunker(semantic, max_chars=3500)
        except ImportError:
            print("Error: langchain-experimental is required for semantic chunking.")
            print("Run: pip install langchain-experimental")
            sys.exit(1)
            
    elif strategy == "metadata":
        # For PDF, 'metadata-aware' often means keeping context of the source
        # We use Recursive as a base but can be extended with specific logic
        return RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    
    else:
        raise ValueError(f"Unknown strategy: {strategy}")
