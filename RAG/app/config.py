"""
config.py
---------
Consolidated configuration for the Production RAG System.
Handles dependency injection factories and guardrail settings.
"""

import os
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langgraph.checkpoint.memory import MemorySaver
from app.services.cache_service import SemanticCache

# Load environment variables from .env file
load_dotenv()

# --- Constants ---
DB_DIR = "./chroma_db"
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")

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

# --- Singletons ---
_semantic_cache = None

# --- Dependency Injection Factories ---

def get_embeddings():
    """Factory for embedding models. Prefers Gemini if API key available."""
    if GOOGLE_API_KEY:
        return GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    return OllamaEmbeddings(
        model="nomic-embed-text",
        base_url=OLLAMA_BASE_URL
    )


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
    """Factory for the main agent Language Model. Prefers Gemini."""
    if GOOGLE_API_KEY:
        return ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0)
    return ChatOllama(
        model="qwen2.5:7b", 
        temperature=0,
        base_url=OLLAMA_BASE_URL
    )


def get_router_llm():
    """Factory for the router / guardrail Language Model. Prefers Gemini."""
    if GOOGLE_API_KEY:
        return ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0)
    return ChatOllama(
        model="qwen2.5:7b", 
        temperature=0,
        base_url=OLLAMA_BASE_URL
    )


def get_semantic_cache():
    """Factory for the Semantic Cache singleton."""
    global _semantic_cache
    if _semantic_cache is None:
        _semantic_cache = SemanticCache(embeddings_model=get_embeddings())
    return _semantic_cache
