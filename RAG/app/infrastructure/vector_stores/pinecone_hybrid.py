from app.interfaces.vector_store import BaseVectorStoreProvider
from app.core.settings import settings

class PineconeHybridProvider(BaseVectorStoreProvider):
    def get_vectorstore(self, embeddings):
        # PineconeHybrid uses a Retriver directly, it doesn't wrap a VectorStore for queries in the same way.
        return None
        
    def get_retriever(self, embeddings):
        print("Initializing Pinecone Serverless Hybrid Search...")
        from langchain_community.retrievers import PineconeHybridSearchRetriever
        from pinecone_text.sparse import BM25Encoder
        from pinecone import Pinecone
        
        bm25_encoder = BM25Encoder().default()
        pc = Pinecone(api_key=settings.pinecone_api_key)
        index = pc.Index(settings.pinecone_index_name)
        
        return PineconeHybridSearchRetriever(
            embeddings=embeddings,
            sparse_encoder=bm25_encoder,
            index=index
        )
