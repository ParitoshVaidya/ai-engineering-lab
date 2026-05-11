.PHONY: run docker setup clean models ingest check

help:
	@echo "RAG System Commands:"
	@echo "  make run      - Run locally (requires venv)"
	@echo "  make docker   - Run using Docker Compose"
	@echo "  make setup    - Install local dependencies"
	@echo "  make check    - Health-check environment and models"
	@echo "  make ingest   - Run data ingestion pipeline"
	@echo "  make evaluate - Run Ragas evaluation"
	@echo "  make models   - Pull required Ollama models"
	@echo "  make clean    - Remove __pycache__ and venv"

setup:
	python3 -m venv venv
	./venv/bin/pip install -r requirements.txt

check:
	@echo "--- Checking Environment ---"
	@if [ ! -d "venv" ]; then echo "❌ venv missing. Run 'make setup'."; else echo "✅ venv found."; fi
	@if ! command -v ollama &> /dev/null; then echo "❌ Ollama missing."; else echo "✅ Ollama installed."; fi
	@if ollama list | grep -q "gemma4:latest"; then echo "✅ gemma4:latest model found."; else echo "❌ gemma4:latest missing. Run 'make models'."; fi
	@if ollama list | grep -q "nomic-embed-text"; then echo "✅ nomic-embed-text model found."; else echo "❌ nomic-embed-text missing. Run 'make models'."; fi


STRATEGY ?= recursive

ingest:
	./venv/bin/python3 pipeline/ingest.py --strategy $(STRATEGY)

models:
	ollama pull gemma4:latest
	ollama pull nomic-embed-text

run:
	./venv/bin/streamlit run frontend/streamlit_app.py

run-api:
	./venv/bin/python3 app/main.py

docker:
	docker compose up --build

evaluate:
	export PYTHONPATH=$PYTHONPATH:$(pwd) && ./venv/bin/python3 app/evaluation/eval_ragas.py

clean:
	rm -rf venv
	find . -type d -name "__pycache__" -exec rm -rf {} +
