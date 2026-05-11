from app.core.settings import settings
from app.interfaces.vector_store import BaseVectorStoreProvider
from app.interfaces.llm_provider import BaseLLMProvider
from langgraph.checkpoint.memory import MemorySaver

class DependencyContainer:
    _vector_providers = {}
    _llm_providers = {}
    
    @classmethod
    def register_vector_provider(cls, name: str, provider_class: type):
        cls._vector_providers[name] = provider_class
        
    @classmethod
    def register_llm_provider(cls, name: str, provider_class: type):
        cls._llm_providers[name] = provider_class
        
    @classmethod
    def get_llm_provider(cls) -> BaseLLMProvider:
        provider_name = "gemini" if settings.google_api_key else "ollama"
        provider_class = cls._llm_providers.get(provider_name)
        if not provider_class:
            raise ValueError(f"LLM Provider '{provider_name}' not registered.")
        return provider_class()
        
    @classmethod
    def get_vector_provider(cls) -> BaseVectorStoreProvider:
        provider_name = settings.vector_store_type
        provider_class = cls._vector_providers.get(provider_name)
        if not provider_class:
            raise ValueError(f"Vector Store Provider '{provider_name}' not registered.")
        return provider_class()

# Auto-register core providers
from app.infrastructure.vector_stores.chroma import ChromaProvider
from app.infrastructure.vector_stores.pinecone import PineconeProvider
from app.infrastructure.vector_stores.weaviate import WeaviateProvider
from app.infrastructure.vector_stores.pinecone_hybrid import PineconeHybridProvider
from app.infrastructure.llms.ollama import OllamaProvider
from app.infrastructure.llms.gemini import GeminiProvider

DependencyContainer.register_vector_provider("chroma", ChromaProvider)
DependencyContainer.register_vector_provider("pinecone", PineconeProvider)
DependencyContainer.register_vector_provider("weaviate", WeaviateProvider)
DependencyContainer.register_vector_provider("pinecone-hybrid", PineconeHybridProvider)

DependencyContainer.register_llm_provider("ollama", OllamaProvider)
DependencyContainer.register_llm_provider("gemini", GeminiProvider)

# Semantic Cache singleton
from app.services.cache_service import SemanticCache
_semantic_cache = None

def get_semantic_cache():
    global _semantic_cache
    if _semantic_cache is None:
        llm_provider = DependencyContainer.get_llm_provider()
        _semantic_cache = SemanticCache(embeddings_model=llm_provider.get_embeddings())
    return _semantic_cache

def get_embeddings():
    return DependencyContainer.get_llm_provider().get_embeddings()

def get_checkpointer():
    if settings.checkpointer_type == "memory":
        return MemorySaver()
    raise ValueError(f"Unsupported Checkpointer: {settings.checkpointer_type}")
