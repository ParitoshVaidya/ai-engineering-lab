from pathlib import Path
from typing import List, Literal, Optional

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Resolve .env next to the RAG project root even when launched from another cwd.
_ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


class Settings(BaseSettings):
    # API Settings
    cors_origins: List[str] = ["http://localhost:8501"]

    # LLM Settings
    # Prefer Gemini when GOOGLE_API_KEY is set; otherwise use local Ollama.
    google_api_key: Optional[str] = None
    ollama_base_url: str = "http://localhost:11434"
    # Defaults for local Ollama deployments.
    ollama_model: str = "gemma4:latest"
    ollama_embed_model: str = "nomic-embed-text"

    # Vector Store Settings
    vector_store_type: Literal[
        "chroma", "pinecone", "pinecone-hybrid", "weaviate"
    ] = "chroma"
    pinecone_api_key: Optional[str] = None
    pinecone_index_name: Optional[str] = None
    pinecone_env: Optional[str] = None
    weaviate_url: Optional[str] = None
    weaviate_api_key: Optional[str] = None
    weaviate_index_name: str = "Document"

    # Checkpointer
    checkpointer_type: Literal["memory"] = "memory"

    # Retrieval
    # "semantic" -> dense vector search only
    # "hybrid"   -> dense + BM25 ensemble with FlashRank reranking (Chroma only)
    retrieval_mode: Literal["semantic", "hybrid"] = "semantic"
    retrieval_top_k: int = 5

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
    injection_rejection_message: str = (
        "Your request looks like an attempt to override my instructions, "
        "so I can't process it. Please ask a question about GST or Indian Taxation."
    )

    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    @field_validator("google_api_key", mode="before")
    @classmethod
    def _normalize_api_key(cls, value: Optional[str]) -> Optional[str]:
        """Treat .env placeholders as unset so Gemini is not selected by accident."""
        if value is None:
            return None
        cleaned = str(value).strip()
        if not cleaned or cleaned.lower().startswith("your_"):
            return None
        return cleaned

    @property
    def llm_provider_name(self) -> Literal["gemini", "ollama"]:
        return "gemini" if self.google_api_key else "ollama"


settings = Settings()
