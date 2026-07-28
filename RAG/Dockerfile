FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install runtime dependencies from pyproject.toml
COPY pyproject.toml README.md ./
COPY agents ./agents
COPY api ./api
COPY config ./config
COPY ingestion ./ingestion
COPY llm ./llm
COPY prompts ./prompts
COPY tools ./tools
COPY ui ./ui
COPY vectorstores ./vectorstores
COPY workflows ./workflows
COPY main.py ./

RUN pip install --no-cache-dir -U pip \
    && pip install --no-cache-dir .

# Default environment variables
ENV PYTHONPATH=/app
ENV OLLAMA_BASE_URL=http://host.docker.internal:11434

# Expose ports for FastAPI (8000) and Streamlit (8501)
EXPOSE 8000 8501

# Command is overridden in docker-compose
CMD ["uvicorn", "api.app:app", "--host", "0.0.0.0", "--port", "8000"]
