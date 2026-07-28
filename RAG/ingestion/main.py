"""
ingest.py
---------
Index PDFs from the data directory into the configured vector store.
"""

import os
import argparse

from ingestion.utils import load_and_chunk_pdfs
from vectorstores.repository import VectorRepository


def ingest(directory_path: str, strategy: str = "recursive"):
    all_docs = load_and_chunk_pdfs(directory_path, strategy)
    
    if not all_docs:
        return

    # Initialize the repository
    repo = VectorRepository()
    
    # Identify unique sources to clean up before adding
    unique_sources = list(set([doc.metadata.get("source") for doc in all_docs if doc.metadata.get("source")]))
    
    for source in unique_sources:
        repo.delete_by_source(source)

    # Persist the new chunks
    repo.add_documents(all_docs)
    
    print(f"Ingestion complete for {repo.db_type}!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest documents into the configured Vector DB.")
    parser.add_argument("--strategy", type=str, default="recursive", choices=["recursive", "semantic", "metadata"])
    args = parser.parse_args()

    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(root_dir, "data")

    ingest(data_dir, strategy=args.strategy)
