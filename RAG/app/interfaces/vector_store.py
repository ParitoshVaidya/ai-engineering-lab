from abc import ABC, abstractmethod
from typing import Any

class BaseVectorStoreProvider(ABC):
    """Abstract interface for Vector Store Providers."""
    
    @abstractmethod
    def get_retriever(self, embeddings: Any) -> Any:
        """Returns a LangChain retriever instance."""
        pass
        
    @abstractmethod
    def get_vectorstore(self, embeddings: Any) -> Any:
        """Returns the raw VectorStore instance (or None if hybrid)."""
        pass
