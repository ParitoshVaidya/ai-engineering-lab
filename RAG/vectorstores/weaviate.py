from vectorstores.base import BaseVectorStoreProvider
from config.settings import settings

class WeaviateProvider(BaseVectorStoreProvider):
    def get_vectorstore(self, embeddings):
        import weaviate
        from langchain_weaviate.vectorstores import WeaviateVectorStore
        
        if not settings.weaviate_url:
            raise ValueError("WEAVIATE_URL must be set.")
            
        auth_config = weaviate.auth.AuthApiKey(api_key=settings.weaviate_api_key) if settings.weaviate_api_key else None
        
        if "weaviate.cloud" in settings.weaviate_url or "weaviate.network" in settings.weaviate_url:
            client = weaviate.connect_to_weaviate_cloud(
                cluster_url=settings.weaviate_url,
                auth_credentials=auth_config,
            )
        else:
            host = settings.weaviate_url.split("://")[-1].split(":")[0]
            port = int(settings.weaviate_url.split(":")[-1]) if ":" in settings.weaviate_url.split("://")[-1] else 8080
            client = weaviate.connect_to_local(
                host=host,
                port=port,
                auth_credentials=auth_config
            )

        return WeaviateVectorStore(
            client=client,
            index_name=settings.weaviate_index_name,
            text_key="text",
            embedding=embeddings
        )
        
    def get_retriever(self, embeddings):
        print("Initializing Weaviate with native Hybrid Search (alpha=0.5)...")
        return self.get_vectorstore(embeddings).as_retriever(
            search_type="hybrid",
            search_kwargs={"k": settings.retrieval_top_k, "alpha": 0.5},
        )
