from app.interfaces.vector_store import BaseVectorStoreProvider
from langchain_chroma import Chroma
import os

DB_DIR = "./chroma_db"

class ChromaProvider(BaseVectorStoreProvider):
    def get_vectorstore(self, embeddings):
        return Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
        
    def get_retriever(self, embeddings):
        return self.get_vectorstore(embeddings).as_retriever(search_kwargs={"k": 5})
