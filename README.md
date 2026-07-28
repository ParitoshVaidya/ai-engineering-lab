# AI Engineering Systems

A collection of production-ready AI applications and agentic workflows.
Each project is structured for review, configuration, and local execution.

---

## Projects

### [Modular RAG System](./RAG)

Retrieval-Augmented Generation for GST and Indian taxation, orchestrated with LangGraph.

- **Orchestration:** LangGraph
- **Stack:** FastAPI, Streamlit, ChromaDB, Gemini or Ollama
- **Capabilities:** Domain and injection guardrails, semantic or hybrid retrieval, FlashRank reranking, groundedness checks

Setup instructions: [`RAG/README.md`](./RAG/README.md).

---

## Tech Stack

- **Frameworks:** [LangChain](https://www.langchain.com/), [LangGraph](https://github.com/langchain-ai/langgraph), [FastAPI](https://fastapi.tiangolo.com/)
- **Models:** Gemini (cloud) or Ollama (local)
- **Vector stores:** ChromaDB; optional Pinecone and Weaviate
- **Observability:** LangSmith

---

## Repository Structure

```text
.
├── RAG/                    # Modular RAG system
│   ├── agents/             # LangGraph nodes
│   ├── tools/              # Retrieval and cache tools
│   ├── workflows/          # Graph definition and run_flow()
│   ├── api/                # FastAPI service
│   ├── ui/                 # Streamlit application
│   └── ingestion/          # Document indexing pipeline
└── ...
```
