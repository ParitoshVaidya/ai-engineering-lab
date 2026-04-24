# AI Engineering Lab

A collection of AI applications, agentic workflows, and LLM architectures built using modern AI frameworks. This repository focuses on turning concepts into practical, scalable AI systems.

---

## Projects

### [Modular RAG System Architecture](./RAG)
A production-ready Retrieval-Augmented Generation (RAG) system with a multi-stage reasoning graph.
- **Orchestration:** LangGraph
- **Core Stack:** FastAPI, ChromaDB, Ollama, Streamlit
- **Key Features:** Domain guardrails, Hybrid Search (Vector + BM25), FlashRank Reranking, and grounding checks.

---

## Tech Stack

- **Frameworks:** [LangChain](https://www.langchain.com/), [LangGraph](https://github.com/langchain-ai/langgraph), [FastAPI](https://fastapi.tiangolo.com/)
- **Models:** Support for Local LLMs using Ollama
- **Vector Stores:** ChromaDB
- **Observability:** LangSmith

---

## Repository Structure

```text
.
├── RAG/                    # Modular RAG System
│   ├── app/                # Backend API & Logic
│   ├── pipeline/           # Data Ingestion
│   └── frontend/           # Streamlit UI
└── ...                     # More Agentic workflows coming soon
```
