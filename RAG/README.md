# Modular RAG System Architecture

This project follows a modular architecture separating core services, retrieval logic, security guardrails, and data pipelines for maximum scalability and maintainability.

## Project Structure

```text
├── app/
│   ├── api/                # API layer (FastAPI routes)
│   ├── core/               # App configuration & DI (settings, dependencies)
│   ├── interfaces/         # Abstract Base Classes (DIP)
│   ├── infrastructure/     # Concrete implementations (DBs, LLMs)
│   ├── schemas/            # Data models & LangGraph state
│   ├── services/           # Core business logic (rag_pipeline)
│   ├── retrieval/          # Search & Ranking orchestration
│   ├── prompts/            # Prompt management (templates, grading)
│   ├── security/           # Guard layers (input_guard)
│   └── main.py             # FastAPI entry point
├── pipeline/               # Offline Data Pipeline
├── frontend/               # Streamlit application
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
| Vector Store | [ChromaDB](https://www.trychroma.com/), [Pinecone](https://www.pinecone.io/), or [Weaviate](https://weaviate.io/) |
| LLM Inference | [Ollama](https://ollama.com/) (gemma4:latest) |
| Sparse Search | [BM25](https://github.com/dorianbrown/rank_bm25) (Chroma only) |
| Reranker | [FlashRank](https://github.com/PrithivirajDamodaran/FlashRank) (Chroma only) |
| Frontend | [Streamlit](https://streamlit.io/) |

## Configuration

Copy `.env.example` to `.env` and fill in your values.

```bash
cp .env.example .env
```

### Vector Store Selection
The system defaults to **ChromaDB** (local). To use **Pinecone**, update your `.env`:

```env
VECTOR_STORE_TYPE=pinecone
PINECONE_API_KEY=your_key
PINECONE_INDEX_NAME=your_index
PINECONE_ENV=your_pinecone_env
```

*To use Pinecone Serverless Hybrid Search (Requires `dotproduct` metric):*
```env
VECTOR_STORE_TYPE=pinecone-hybrid
```

To use **Weaviate** (Cloud or Local):

```env
VECTOR_STORE_TYPE=weaviate
WEAVIATE_URL=https://your-sandbox.weaviate.cloud
WEAVIATE_API_KEY=your_key
WEAVIATE_INDEX_NAME=Document
```

*Note: When using Pinecone, the system switches to `semantic_retriever.py` (direct vector similarity). When using Weaviate, the system automatically enables native server-side Hybrid Search in `semantic_retriever.py`.*

### Optional Step: Set up LangSmith for tracing and observability.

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
make check
```

### 2. Ingestion
Place PDFs in `data/` and index them. The command automatically uses your `VECTOR_STORE_TYPE` from `.env` through the centralized VectorRepository:
```bash
make ingest
```

#### Chunking Strategies
You can specify the chunking strategy using the `STRATEGY` variable (choices: `recursive`, `semantic`, `metadata`):
```bash
make ingest STRATEGY=semantic
```

### 3. Run
Launch the frontend (Streamlit):
```bash
make run
```
Launch the backend (FastAPI):
```bash
make run-api
```

## Evaluation

The system uses [Ragas](https://ragas.io/) for evaluating the RAG pipeline. It measures:
- **Faithfulness:** Is the answer grounded in the retrieved context?
- **Answer Relevancy:** How relevant is the answer to the question?
- **Context Precision:** Is the retrieved context relevant to the question?
- **Context Recall:** Does the retrieved context cover all parts of the ground truth?

To run the evaluation:
```bash
make evaluate
```
Results are saved to `app/evaluation/eval_results.csv`.

## Production Readiness

This system is designed with production patterns:
- **Modular Design:** Decoupled interfaces for Vector Stores and LLMs (Dependency Inversion).
- **Hybrid Search:** Combines semantic (Pinecone/Chroma) with keyword search (BM25).
- **Reranking:** Integrated FlashRank for high-precision retrieval.
- **Guardrails:** Input and Output validation to prevent hallucinations and prompt injection.
- **Observability:** Native support for LangSmith tracing.
- **Scalability:** Pluggable support for Pinecone and Weaviate cloud providers.
- **Automated Evaluation:** Continuous testing using Ragas.

## Architecture

The system implements a **multi-stage reasoning graph** orchestrated by LangGraph:

```mermaid
graph TD
    A[User Query] --> B[Input Guardrail]
    B -- In-Scope --> C[Semantic Cache]
    B -- Out-of-Scope --> K[Rejection Message]
    C -- Miss --> D[Hybrid Retrieval]
    C -- Hit --> L[Cached Response]
    D --> E[FlashRank Reranking]
    E --> F[Agentic reasoning]
    F --> G[Generation]
    G --> H[Output Guardrail]
    H -- Grounded --> I[Final Answer]
    H -- Hallucination --> J[Retry/Rewrite]
```

### Components
1. **Input Guard:** Validates if the query is within the taxation domain using Pydantic schemas.
2. **Hybrid Retrieval:** Combined Vector (Dense) and BM25 (Sparse) search for maximum recall.
3. **Reranking:** High-precision re-ordering using FlashRank (TinyBERT cross-encoder).
4. **Agentic Logic:** LangGraph state machine handles complex query decomposition.
5. **Generation:** Synthesizes an answer using the top-ranked context.
6. **Output Guard:** Validates the answer for hallucinations and grounding before delivery.

## API Endpoints

Once the FastAPI server is running (`python app/main.py`), you can access the following endpoints:

| Endpoint | Method | Description |
|---|---|---|
| `/api/query` | `POST` | Execute a RAG query |
| `/api/health` | `GET` | System health check |
| `/docs` | `GET` | Interactive Swagger documentation |

