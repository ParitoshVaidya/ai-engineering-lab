"""
pdf_extractor.py
----------------
Logic for extracting text from PDF files.
"""

from langchain_community.document_loaders import PyPDFLoader

def extract_pdf(file_path: str):
    loader = PyPDFLoader(file_path)
    return loader.load()
