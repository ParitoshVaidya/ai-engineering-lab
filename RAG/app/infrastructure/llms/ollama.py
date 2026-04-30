from app.interfaces.llm_provider import BaseLLMProvider
from langchain_ollama import ChatOllama, OllamaEmbeddings
from app.core.settings import settings

class OllamaProvider(BaseLLMProvider):
    def get_agent_llm(self):
        return ChatOllama(model=settings.ollama_model, temperature=0, base_url=settings.ollama_base_url)
        
    def get_router_llm(self):
        return ChatOllama(model=settings.ollama_model, temperature=0, base_url=settings.ollama_base_url)
        
    def get_embeddings(self):
        return OllamaEmbeddings(model=settings.ollama_embed_model, base_url=settings.ollama_base_url)
