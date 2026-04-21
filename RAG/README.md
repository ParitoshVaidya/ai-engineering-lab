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
| Frontend | [Streamlit](https://streamlit.io/) |

## Environment Setup

Optional Step: Set up LangSmith for tracing and observability. Create a `.env` file in the root directory:

```bash
# Optional for Tracing and Observability (LangSmith)
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_PROJECT='Project Name'
```

## Getting Started

### Setup
It is recommended to use a virtual environment to manage dependencies:
```bash
# Create a virtual environment
python3 -m venv venv

# Activate it (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Ollama Models
Ensure you have Ollama installed and pull the required models:
```bash
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
```

### Ingestion
Place your PDFs in `data/` and run the ingestion pipeline:
```bash
python pipeline/ingest.py
```

### Running the App
You can run the Streamlit frontend:
```bash
streamlit run frontend/app.py
```

Or start the FastAPI backend:
```bash
python app/main.py
```

## Architecture

The system uses a multi-stage reasoning graph:
1. **Input Guard:** Validates if the query is within the taxation domain.
2. **Hybrid Retrieval:** Fetches relevant snippets from ChromaDB.
3. **Generation:** Synthesizes an answer using the retrieved context.
4. **Output Guard:** Validates the answer for hallucinations and grounding.

## API Endpoints

Once the FastAPI server is running (`python app/main.py`), you can access the following endpoints:

| Endpoint | Method | Description |
|---|---|---|
| `/api/query` | `POST` | Execute a RAG query |
| `/api/health` | `GET` | System health check |
| `/docs` | `GET` | Interactive Swagger documentation |

