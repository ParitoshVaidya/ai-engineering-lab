"""
config.py
---------
Consolidated configuration for the Production RAG System.
Handles dependency injection factories and guardrail settings.
"""

import os
from langchain_chroma import Chroma
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langgraph.checkpoint.memory import MemorySaver

# --- Constants ---
DB_DIR = "./chroma_db"

# --- Guardrail Settings ---
ALLOWED_DOMAINS = [
    "GST (Goods and Services Tax)",
    "Indian Indirect Taxation",
    "Finance and Tax Law",
    "GST Registration and Filing",
    "Input Tax Credit (ITC)",
]

REJECTION_MESSAGE = (
    "I'm sorry, but I can only assist with questions related to "
    "GST, Indian Taxation, and Finance. Your question appears to be "
    "outside of my specialized knowledge domain."
)

# --- Dependency Injection Factories ---

def get_embeddings():
    """Factory for embedding models. Can be extended to support OpenAI, Cohere, etc."""
    return OllamaEmbeddings(model="nomic-embed-text")


def get_vector_store():
    """Factory for Vector Database instances (Chroma, Postgres, etc.)"""
    db_type = os.environ.get("VECTOR_STORE_TYPE", "chroma").lower()

    if db_type == "chroma":
        return Chroma(persist_directory=DB_DIR, embedding_function=get_embeddings())
    else:
        raise ValueError(f"Unsupported Vector Store: {db_type}")


def get_checkpointer():
    """Factory for LangGraph checkpointer / memory store."""
    checkpointer_type = os.environ.get("CHECKPOINTER_TYPE", "memory").lower()

    if checkpointer_type == "memory":
        return MemorySaver()
    else:
        raise ValueError(f"Unsupported Checkpointer Type: {checkpointer_type}")


def get_agent_llm():
    """Factory for the main agent Language Model."""
    return ChatOllama(model="qwen2.5:7b", temperature=0)


def get_router_llm():
    """Factory for the router / guardrail Language Model."""
    return ChatOllama(model="qwen2.5:7b", temperature=0)
