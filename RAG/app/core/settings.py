from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List, Optional

class Settings(BaseSettings):
    # LLM Settings
    google_api_key: Optional[str] = None
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "gemma4:latest"
    ollama_embed_model: str = "nomic-embed-text"
    
    # Vector Store Settings
    vector_store_type: str = "chroma"
    pinecone_api_key: Optional[str] = None
    pinecone_index_name: Optional[str] = None
    pinecone_env: Optional[str] = None
    weaviate_url: Optional[str] = None
    weaviate_api_key: Optional[str] = None
    weaviate_index_name: str = "Document"
    
    # Checkpointer
    checkpointer_type: str = "memory"
    
    # Guardrails
    allowed_domains: List[str] = [
        "GST (Goods and Services Tax)",
        "Indian Indirect Taxation",
        "Finance and Tax Law",
        "GST Registration and Filing",
        "Input Tax Credit (ITC)",
    ]
    rejection_message: str = (
        "I'm sorry, but I can only assist with questions related to "
        "GST, Indian Taxation, and Finance. Your question appears to be "
        "outside of my specialized knowledge domain."
    )
    
    # Allow extra fields for flexibility (like LangSmith)
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        case_sensitive=False
    )

# Instantiate a global settings object
settings = Settings()
