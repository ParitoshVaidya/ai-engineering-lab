from abc import ABC, abstractmethod
from typing import Any

class BaseLLMProvider(ABC):
    """Abstract interface for LLM Providers."""
    
    @abstractmethod
    def get_agent_llm(self) -> Any:
        pass
        
    @abstractmethod
    def get_router_llm(self) -> Any:
        pass
        
    @abstractmethod
    def get_embeddings(self) -> Any:
        pass
