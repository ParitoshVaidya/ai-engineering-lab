"""
ingest.py
---------
Offline Data Pipeline for document ingestion.
"""

import os
import sys
import shutil
import glob
import argparse
from langchain_community.document_loaders import PyPDFLoader

# Add root directory to python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.config import get_embeddings, get_vector_store, DB_DIR
from chunking import get_splitter


def ingest_directory(directory_path: str, strategy: str = "recursive"):
    print(f"Initializing embeddings for strategy: {strategy}...")
    embeddings = get_embeddings()

    if os.path.exists(DB_DIR):
        print(f"Clearing existing database at {DB_DIR}...")
        shutil.rmtree(DB_DIR)

    pdf_files = glob.glob(os.path.join(directory_path, "*.pdf"))
    if not pdf_files:
        print(f"No PDFs found in {directory_path}.")
        return

    all_docs = []
    text_splitter = get_splitter(strategy, embeddings)

    for pdf in pdf_files:
        print(f"Loading {os.path.basename(pdf)}...")
        loader = PyPDFLoader(pdf)
        documents = loader.load()

        # Split documents
        docs = text_splitter.split_documents(documents)

        # Post-processing for 'metadata' strategy
        if strategy == "metadata":
            for doc in docs:
                doc.metadata["doc_name"] = os.path.basename(pdf)
                # Add a 'context' field to page_content if desired
                # doc.page_content = f"Source: {doc.metadata['doc_name']} | {doc.page_content}"

        all_docs.extend(docs)

    print(f"Persisting {len(all_docs)} total chunks to Vector Store...")
    vectorstore = get_vector_store()
    vectorstore.add_documents(documents=all_docs)
    print("Ingestion complete!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Ingest documents into the RAG system."
    )
    parser.add_argument(
        "--strategy",
        type=str,
        default="recursive",
        choices=["recursive", "semantic", "metadata"],
        help="Chunking strategy to use (default: recursive)",
    )
    args = parser.parse_args()

    current_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.dirname(current_dir)
    data_dir = os.path.join(root_dir, "data")

    ingest_directory(data_dir, strategy=args.strategy)
