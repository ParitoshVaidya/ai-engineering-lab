# Modular RAG System

A modular Retrieval-Augmented Generation (RAG) service for GST and Indian taxation questions.

The codebase separates orchestration, retrieval, providers, and delivery interfaces so the same workflow can be run from the API, UI, or CLI. Configure providers and strategies through environment settings without changing graph logic.

## Project Structure

```text
├── agents/                 # LangGraph node implementations
├── tools/                  # Retrieval, reranking, and semantic cache
├── workflows/              # Graph, state, dependencies, and run_flow()
├── llm/                    # LLM provider interface and adapters
├── vectorstores/           # Vector store interface, adapters, and repository
├── prompts/                # Shared prompt templates
├── config/                 # Environment settings
├── ingestion/              # PDF extraction, chunking, and indexing
├── evaluation/             # Ragas evaluation and golden dataset
├── api/                    # FastAPI service
├── ui/                     # Streamlit application
├── tests/                  # Unit and workflow tests
├── docs/                   # Architecture notes
├── scripts/                # Setup and verification helpers
├── data/                   # Source PDF directory
├── main.py                 # CLI entry point
├── langgraph.json          # LangGraph Studio configuration
├── pyproject.toml          # Project metadata and dependencies
└── README.md
```

All delivery interfaces call one application entry point: `workflows.runner.run_flow()`.

## Installation

```bash
# Runtime dependencies
pip install .

# Runtime + evaluation and tests
pip install -e ".[dev]"
```

## Tech Stack

| Layer | Technology |
|---|---|
| API | [FastAPI](https://fastapi.tiangolo.com/) |
| Orchestration | [LangGraph](https://github.com/langchain-ai/langgraph) |
| Vector store | [ChromaDB](https://www.trychroma.com/), [Pinecone](https://www.pinecone.io/), or [Weaviate](https://weaviate.io/) |
| LLM | [Gemini](https://ai.google.dev/) (cloud) or [Ollama](https://ollama.com/) (local) |
| Sparse search | [BM25](https://github.com/dorianbrown/rank_bm25) (Chroma hybrid mode) |
| Reranker | [FlashRank](https://github.com/PrithivirajDamodaran/FlashRank) (Chroma hybrid mode) |
| UI | [Streamlit](https://streamlit.io/) |

## Configuration

```bash
cp .env.example .env
```

Set `GOOGLE_API_KEY` for Gemini, or leave it unset to use local Ollama. See `.env.example` for the full option list.

### Vector store

Default: **ChromaDB** (local).

```env
VECTOR_STORE_TYPE=pinecone
PINECONE_API_KEY=your_key
PINECONE_INDEX_NAME=your_index
PINECONE_ENV=your_pinecone_env
```

Pinecone serverless hybrid search (`dotproduct` metric required):

```env
VECTOR_STORE_TYPE=pinecone-hybrid
```

Weaviate:

```env
VECTOR_STORE_TYPE=weaviate
WEAVIATE_URL=https://your-sandbox.weaviate.cloud
WEAVIATE_API_KEY=your_key
WEAVIATE_INDEX_NAME=Document
```

### Retrieval mode

Selected in `tools/factory.py` via:

```env
# Dense vector search (default)
RETRIEVAL_MODE=semantic

# BM25 + dense ensemble, then FlashRank reranking
RETRIEVAL_MODE=hybrid
```

In-process hybrid search loads the full corpus for BM25, so it is implemented for Chroma. On cloud stores, the factory uses the provider’s native retriever (Weaviate hybrid, or Pinecone hybrid when configured). The first hybrid run may download a ~15MB FlashRank model.

If Chroma is empty, the system seeds a built-in GST knowledge sample so queries work before you ingest PDFs.

### LangSmith (optional)

```env
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_PROJECT=ai-engineering-rag
```

## Getting Started

### Recommended: Gemini + Chroma

No local models, Docker, or PDF ingestion required for the initial run.

**Windows**

```powershell
cd RAG
copy .env.example .env
# Set GOOGLE_API_KEY in .env (https://aistudio.google.com/apikey)
.\scripts\get_started.ps1
```

**macOS / Linux**

```bash
cd RAG
cp .env.example .env
# Set GOOGLE_API_KEY in .env (https://aistudio.google.com/apikey)
bash scripts/get_started.sh
```

The setup script creates a virtual environment, installs the project, validates configuration, and runs one end-to-end query through `run_flow()`.

After setup succeeds:

```bash
python main.py "What is GST?"
streamlit run ui/app.py
uvicorn api.app:app --reload
```

**Manual steps**

```bash
cd RAG
python -m venv venv
# Windows: .\venv\Scripts\activate
# Unix:    source venv/bin/activate
pip install -U pip
pip install -e ".[dev]"
cp .env.example .env   # then set GOOGLE_API_KEY
python scripts/check_setup.py
python scripts/smoke_test.py
```

### Local Ollama

Use when `GOOGLE_API_KEY` is unset.

```bash
# Install from https://ollama.com
ollama pull gemma4:latest
ollama pull nomic-embed-text
python scripts/check_setup.py
python main.py "What is GST?"
```

### Docker

```bash
cp .env.example .env   # set GOOGLE_API_KEY
make docker
```

### Document ingestion

```bash
# Place PDFs in data/
make ingest
# or: python -m ingestion.main --strategy recursive
```

Strategies: `recursive` (default), `semantic`, `metadata`.

### Makefile targets

Requires Make (Unix, Git Bash, or Make for Windows):

```bash
make setup
make check
make run          # Streamlit
make run-api      # FastAPI
make cli Q="What is GST?"
make evaluate
make test
```

## Evaluation

[Ragas](https://ragas.io/) scores the live pipeline on:

- **Faithfulness** — answer grounded in retrieved context
- **Answer relevancy** — answer addresses the question
- **Context precision** — retrieved context is relevant
- **Context recall** — retrieved context covers the reference answer

```bash
make evaluate
```

Questions come from `evaluation/golden_dataset.json`. The configured LLM provider acts as the judge. Results print to the console; per-question rows are written to `evaluation/eval_results.csv`.

The default dataset aligns with the built-in GST sample, so you can compare `RETRIEVAL_MODE=semantic` and `hybrid` without custom documents. Custom datasets:

```bash
python -m evaluation.eval_ragas --dataset path/to/your_dataset.json
```

## Feature Configuration

| Feature | Configuration | Location |
|---|---|---|
| Chunking strategy | `make ingest STRATEGY=recursive\|semantic\|metadata` | `ingestion/chunking.py` |
| Vector store | `VECTOR_STORE_TYPE=chroma\|pinecone\|pinecone-hybrid\|weaviate` | `vectorstores/` |
| LLM provider | `GOOGLE_API_KEY` set → Gemini; otherwise Ollama | `llm/` |
| Retrieval strategy | `RETRIEVAL_MODE=semantic\|hybrid` | `tools/factory.py` |
| Top-k chunks | `RETRIEVAL_TOP_K=5` | `config/settings.py` |
| Domain guardrail | `ALLOWED_DOMAINS` | `config/settings.py`, `prompts/templates.py` |
| Injection guard | Pattern list | `agents/input_guard.py` |
| Evaluation | `make evaluate` | `evaluation/eval_ragas.py` |

## Architecture

LangGraph runs a multi-stage workflow:

```mermaid
graph TD
    A[API / UI / CLI / Evaluation] --> R[async run_flow]
    R --> C{Semantic Cache}
    C -- Hit --> L[Cached Response]
    C -- Miss --> B[Input Guard]
    B -- Injection or Out-of-Scope --> K[Rejection Message]
    B -- In-Scope --> D[Retrieval: semantic or hybrid]
    D -- No context found --> K
    D -- Context --> G[Generation]
    G --> H[Output Guard: groundedness]
    H -- Grounded --> I[Final Answer]
    H -- Hallucination --> G
```

### Pipeline stages

1. **Application boundary** — API, UI, CLI, and evaluation invoke `workflows.runner.run_flow()`.
2. **Semantic cache** — returns a prior answer when a new question is close in embedding space.
3. **Input guard** — rejects prompt-injection patterns, then classifies domain scope against `ALLOWED_DOMAINS`.
4. **Retrieval** — semantic or hybrid search based on `RETRIEVAL_MODE`. Empty results stop the run with a rejection message.
5. **Generation** — answers strictly from retrieved context.
6. **Output guard** — judges groundedness; ungrounded answers retry generation up to three times, then return a fallback message.

### Design principles

- Provider interfaces for LLMs and vector stores (dependency inversion)
- Hybrid retrieval (dense + BM25) with optional FlashRank reranking
- Input and output guardrails for scope, injection, and hallucination control
- Semantic caching ahead of the graph
- LangSmith tracing support
- Pluggable Chroma, Pinecone, and Weaviate backends
- Ragas-based offline evaluation

For a deployed environment, add authentication, a durable checkpointer and cache, and environment-specific CORS settings as needed.

Further detail: [`docs/architecture.md`](./docs/architecture.md).

## API Endpoints

With the API running (`make run-api` or `uvicorn api.app:app`):

| Endpoint | Method | Description |
|---|---|---|
| `/api/query` | `POST` | Execute a RAG query |
| `/api/health` | `GET` | Health check |
| `/docs` | `GET` | OpenAPI / Swagger UI |
