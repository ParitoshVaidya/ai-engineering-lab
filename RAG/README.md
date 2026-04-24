# Modular RAG System Architecture

This project follows a modular architecture separating core services, retrieval logic, security guardrails, and data pipelines for maximum scalability and maintainability.

## Project Structure

```text
├── app/
│   ├── main.py             # FastAPI entry point & route definitions
│   ├── config.py           # Consolidated configuration & DI factories
│   ├── models.py           # Pydantic schemas & LangGraph state types
│   ├── routes/             # API layer (query, health)
│   ├── services/           # Core business logic (rag_pipeline, query_router)
│   ├── retrieval/          # Search & Ranking (hybrid_retriever)
│   ├── prompts/            # Prompt management (templates, grading)
│   └── security/           # Guard layers (input_guard)
├── pipeline/               # Offline Data Pipeline
│   ├── ingest.py           # Main ingestion script
│   ├── chunking.py         # Modular chunking strategies (Recursive, Semantic, Metadata)
│   └── extractors/         # Document-specific extractors (PDF, etc.)
├── frontend/               # Streamlit application
│   └── app.py
├── data/                   # Source documents directory
├── langgraph.json          # LangGraph Studio configuration
├── requirements.txt        # Project dependencies
└── README.md
```

## Tech Stack

| Layer | Technology |
|---|---|
| API Framework | [FastAPI](https://fastapi.tiangolo.com/) |
| Orchestration | [LangGraph](https://github.com/langchain-ai/langgraph) |
| Vector Store | [ChromaDB](https://www.trychroma.com/) |
| LLM Inference | [Ollama](https://ollama.com/) (qwen2.5:7b) |
| Sparse Search | [BM25](https://github.com/dorianbrown/rank_bm25) |
| Reranker | [FlashRank](https://github.com/PrithivirajDamodaran/FlashRank) |
| Frontend | [Streamlit](https://streamlit.io/) |

## Configuration

Copy `.env.example` to `.env` and fill in your values.

```bash
cp .env.example .env
```

Optional Step: Set up LangSmith for tracing and observability.

```bash
# Optional for Tracing and Observability (LangSmith)
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_PROJECT='Project Name'
```

# Getting Started

Choose one of the following paths:

## Quick Start (Cloud - Easiest)

No local model setup required.

```bash
# 1. Set your API Key
export GOOGLE_API_KEY=your_key_here

# 2. Launch
make docker  # Or 'make run'
```

---

## Option B: Docker (Local Models)

Run locally but in containers.

```bash
# 1. Pull models
make models

# 2. Launch
make docker
```

---

## Option C: Manual Setup (No Docker)

### 1. Environment Setup
```bash
make setup
make models
```

### 2. Ingestion
Place PDFs in `data/` and index them:
```bash
python pipeline/ingest.py
```

### 3. Run
```bash
make run
```

## Architecture

The system uses a multi-stage reasoning graph:
1. **Input Guard:** Validates if the query is within the taxation domain.
2. **Hybrid Retrieval:** Combined Vector (Dense) and BM25 (Sparse) search for maximum recall.
3. **Reranking:** High-precision re-ordering using FlashRank (TinyBERT cross-encoder).
4. **Generation:** Synthesizes an answer using the top-ranked context.
5. **Output Guard:** Validates the answer for hallucinations and grounding.

## API Endpoints

Once the FastAPI server is running (`python app/main.py`), you can access the following endpoints:

| Endpoint | Method | Description |
|---|---|---|
| `/api/query` | `POST` | Execute a RAG query |
| `/api/health` | `GET` | System health check |
| `/docs` | `GET` | Interactive Swagger documentation |

