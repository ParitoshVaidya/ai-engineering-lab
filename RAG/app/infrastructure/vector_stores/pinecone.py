from app.interfaces.vector_store import BaseVectorStoreProvider
from app.core.settings import settings

class PineconeProvider(BaseVectorStoreProvider):
    def get_vectorstore(self, embeddings):
        from langchain_pinecone import PineconeVectorStore
        
        if not settings.pinecone_api_key or not settings.pinecone_index_name:
            raise ValueError("PINECONE_API_KEY and PINECONE_INDEX_NAME must be set.")
            
        return PineconeVectorStore(
            index_name=settings.pinecone_index_name, 
            embedding=embeddings,
            pinecone_api_key=settings.pinecone_api_key
        )
        
    def get_retriever(self, embeddings):
        return self.get_vectorstore(embeddings).as_retriever(search_kwargs={"k": 5})
