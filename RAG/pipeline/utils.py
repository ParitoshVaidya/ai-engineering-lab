"""
utils.py
--------
Shared utilities for document loading and chunking.
"""

import os
import glob
from langchain_community.document_loaders import PyPDFLoader
from pipeline.chunking import get_splitter
from app.core.dependencies import get_embeddings

from tqdm import tqdm

def load_and_chunk_pdfs(directory_path: str, strategy: str = "recursive"):
    """
    Loads all PDFs in a directory and splits them based on the given strategy.
    Returns a list of LangChain Document objects.
    """
    pdf_files = glob.glob(os.path.join(directory_path, "*.pdf"))
    if not pdf_files:
        print(f"No PDFs found in {directory_path}.")
        return []

    print(f"Initializing embeddings for strategy: {strategy}...")
    embeddings = get_embeddings()
    text_splitter = get_splitter(strategy, embeddings)
    
    all_docs = []

    print(f"Processing {len(pdf_files)} files...")
    for pdf in tqdm(pdf_files, desc="Loading documents"):
        loader = PyPDFLoader(pdf)
        documents = loader.load()

        # Split documents
        docs = text_splitter.split_documents(documents)

        # Filter out empty or whitespace-only chunks (Gemini throws error on empty parts)
        docs = [d for d in docs if d.page_content and d.page_content.strip()]

        # Post-processing
        for doc in docs:
            doc.metadata["source"] = pdf

        if strategy == "metadata":
            for doc in docs:
                doc.metadata["doc_name"] = os.path.basename(pdf)

        all_docs.extend(docs)

    return all_docs
