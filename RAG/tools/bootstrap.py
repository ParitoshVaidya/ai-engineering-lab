"""
bootstrap.py
------------
Seeds Chroma with built-in GST sample text when the local store is empty.
"""

from langchain_text_splitters import RecursiveCharacterTextSplitter

from config.settings import settings
from prompts.templates import DEFAULT_KNOWLEDGE_BASE


def seed_if_empty(vectorstore) -> None:
    """Loads the built-in GST sample text when the local Chroma store holds no vectors."""
    if settings.vector_store_type.lower() != "chroma":
        return

    try:
        existing = vectorstore.get(limit=1)
    except Exception as e:
        print(f"WARNING: Could not inspect the vector store: {e}")
        return

    if existing and existing.get("ids"):
        return

    print(
        "WARNING: Vector store is empty. Seeding built-in GST sample text. "
        "Run ingestion to index your own PDFs."
    )
    docs = RecursiveCharacterTextSplitter(chunk_size=500).create_documents(
        [DEFAULT_KNOWLEDGE_BASE]
    )
    vectorstore.add_documents(documents=docs)
