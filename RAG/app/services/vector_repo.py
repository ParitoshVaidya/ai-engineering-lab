"""
vector_repo.py
--------------
Centralized Data Access Layer (Repository Pattern) for Vector Databases.
Abstracts the underlying vector database implementation (Chroma, Pinecone, Weaviate).
"""

import os
import shutil
from typing import List
from langchain_core.documents import Document
from app.core.dependencies import DependencyContainer
from app.infrastructure.vector_stores.chroma import DB_DIR

from app.core.settings import settings

class VectorRepository:
    def __init__(self):
        self.llm_provider = DependencyContainer.get_llm_provider()
        self.embeddings = self.llm_provider.get_embeddings()
        self.vector_provider = DependencyContainer.get_vector_provider()
        
        self.db_type = settings.vector_store_type.lower()
        self.vectorstore = self.vector_provider.get_vectorstore(self.embeddings)
        
        # For hybrid retrievers that don't use standard VectorStore add/delete
        if self.db_type == "pinecone-hybrid":
            self.retriever = self.vector_provider.get_retriever(self.embeddings)
            
    def add_documents(self, documents: List[Document]):
        """Adds documents to the vector store."""
        if not documents:
            return
        print(f"Persisting {len(documents)} total chunks to {self.db_type.capitalize()}...")
        if self.db_type == "pinecone-hybrid":
            texts = [doc.page_content for doc in documents]
            metadatas = [doc.metadata for doc in documents]
            self.retriever.add_texts(texts, metadatas=metadatas)
        else:
            self.vectorstore.add_documents(documents=documents)
        
    def delete_by_source(self, source_name: str):
        """Deletes documents matching a specific source metadata field."""
        print(f"Cleaning up existing vectors for: {os.path.basename(source_name)}...")
        if self.db_type in ["pinecone", "weaviate"]:
            try:
                self.vectorstore.delete(filter={"source": source_name})
            except Exception as e:
                print(f"  Note: No existing vectors found or delete failed for {source_name}: {e}")
        elif self.db_type == "pinecone-hybrid":
            try:
                self.retriever.index.delete(filter={"source": source_name})
            except Exception as e:
                print(f"  Note: No existing vectors found or delete failed for {source_name}: {e}")
        elif self.db_type == "chroma":
            try:
                result = self.vectorstore.get(where={"source": source_name})
                if result and result.get("ids"):
                    self.vectorstore.delete(ids=result["ids"])
            except Exception as e:
                print(f"  Note: Could not delete {source_name} from Chroma: {e}")
                
    def clear_all(self):
        """Clears the entire database (primarily used for local DBs)."""
        if self.db_type == "chroma":
            if os.path.exists(DB_DIR):
                print(f"Clearing existing local database at {DB_DIR}...")
                shutil.rmtree(DB_DIR)
                # Reinitialize since directory was deleted
                self.vectorstore = get_vector_store()
        else:
            print(f"Full clear not implemented for cloud DB: {self.db_type}. Use delete_by_source.")
