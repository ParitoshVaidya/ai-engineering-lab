"""
hybrid_search.py
----------------
Hybrid retrieval: dense vectors + BM25, optionally reranked with FlashRank.

BM25 requires an in-memory corpus, so this path targets Chroma. Cloud providers
fall back to their native retriever (Weaviate hybrid or Pinecone hybrid).
"""

from langchain_classic.retrievers import (
    ContextualCompressionRetriever,
    EnsembleRetriever,
)
from langchain_community.document_compressors.flashrank_rerank import FlashrankRerank
from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document

from config.settings import settings
from tools.bootstrap import seed_if_empty
from workflows.dependencies import DependencyContainer


def build_hybrid_retriever():
    """Builds a BM25 + vector ensemble retriever with FlashRank reranking."""
    print("--- Building HYBRID retriever (BM25 + vector, FlashRank rerank) ---")
    embeddings = DependencyContainer.get_llm_provider().get_embeddings()
    vector_provider = DependencyContainer.get_vector_provider()
    db_type = settings.vector_store_type.lower()
    top_k = settings.retrieval_top_k

    if db_type != "chroma":
        print(
            f"WARNING: In-process hybrid search is implemented for Chroma only. "
            f"Falling back to the native '{db_type}' retriever."
        )
        return vector_provider.get_retriever(embeddings)

    vectorstore = vector_provider.get_vectorstore(embeddings)
    seed_if_empty(vectorstore)

    # BM25 is built from the documents already stored in Chroma, so ingestion
    # stays a single pass and both halves of the ensemble see the same corpus.
    stored = vectorstore.get()
    texts = stored.get("documents") or []
    if not texts:
        print("WARNING: Vector store is empty, so BM25 has nothing to index. Using dense search only.")
        return vector_provider.get_retriever(embeddings)

    metadatas = stored.get("metadatas") or [{}] * len(texts)
    corpus = [
        Document(page_content=text, metadata=meta or {})
        for text, meta in zip(texts, metadatas)
    ]
    print(f"Indexing {len(corpus)} chunks for BM25...")

    bm25_retriever = BM25Retriever.from_documents(corpus)
    bm25_retriever.k = top_k
    vector_retriever = vectorstore.as_retriever(search_kwargs={"k": top_k})

    ensemble = EnsembleRetriever(
        retrievers=[bm25_retriever, vector_retriever],
        weights=[0.5, 0.5],
    )

    # Downloads a ~15MB cross-encoder on first use.
    compressor = FlashrankRerank(model="ms-marco-TinyBERT-L-2-v2")
    return ContextualCompressionRetriever(
        base_compressor=compressor,
        base_retriever=ensemble,
    )
