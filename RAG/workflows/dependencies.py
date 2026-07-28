from config.settings import settings
from llm.base import BaseLLMProvider
from llm.gemini import GeminiProvider
from llm.ollama import OllamaProvider
from langgraph.checkpoint.memory import MemorySaver
from tools.semantic_cache import SemanticCache
from vectorstores.base import BaseVectorStoreProvider
from vectorstores.chroma import ChromaProvider
from vectorstores.pinecone import PineconeProvider
from vectorstores.pinecone_hybrid import PineconeHybridProvider
from vectorstores.weaviate import WeaviateProvider


class DependencyContainer:
    _vector_providers: dict[str, type] = {}
    _llm_providers: dict[str, type] = {}

    @classmethod
    def register_vector_provider(cls, name: str, provider_class: type) -> None:
        cls._vector_providers[name] = provider_class

    @classmethod
    def register_llm_provider(cls, name: str, provider_class: type) -> None:
        cls._llm_providers[name] = provider_class

    @classmethod
    def get_llm_provider(cls) -> BaseLLMProvider:
        provider_name = settings.llm_provider_name
        provider_class = cls._llm_providers.get(provider_name)
        if not provider_class:
            raise ValueError(f"LLM Provider '{provider_name}' not registered.")
        print(f"--- Using LLM provider: {provider_name} ---")
        return provider_class()

    @classmethod
    def get_vector_provider(cls) -> BaseVectorStoreProvider:
        provider_name = settings.vector_store_type
        provider_class = cls._vector_providers.get(provider_name)
        if not provider_class:
            raise ValueError(
                f"Vector Store Provider '{provider_name}' not registered. "
                "Set VECTOR_STORE_TYPE to one of: chroma, pinecone, pinecone-hybrid, weaviate."
            )
        return provider_class()


DependencyContainer.register_vector_provider("chroma", ChromaProvider)
DependencyContainer.register_vector_provider("pinecone", PineconeProvider)
DependencyContainer.register_vector_provider("weaviate", WeaviateProvider)
DependencyContainer.register_vector_provider("pinecone-hybrid", PineconeHybridProvider)

DependencyContainer.register_llm_provider("ollama", OllamaProvider)
DependencyContainer.register_llm_provider("gemini", GeminiProvider)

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
