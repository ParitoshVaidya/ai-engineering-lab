.PHONY: help run run-api cli docker setup clean models ingest check evaluate test smoke

help:
	@echo "RAG System Commands:"
	@echo "  make setup    - Create venv and install project with dev extras"
	@echo "  make check    - Validate runtime readiness"
	@echo "  make smoke    - Run end-to-end verification query"
	@echo "  make run      - Streamlit UI"
	@echo "  make run-api  - FastAPI server"
	@echo "  make cli Q='What is GST?' - CLI question"
	@echo "  make ingest   - Index PDFs from data/"
	@echo "  make evaluate - Run Ragas evaluation"
	@echo "  make test     - Run automated tests"
	@echo "  make models   - Pull local Ollama models"
	@echo "  make docker   - Run with Docker Compose"
	@echo "  make clean    - Remove venv and caches"

setup:
	python3 -m venv venv
	./venv/bin/pip install -U pip
	./venv/bin/pip install -e ".[dev]"

check:
	./venv/bin/python3 scripts/check_setup.py

smoke:
	./venv/bin/python3 scripts/smoke_test.py

STRATEGY ?= recursive

ingest:
	./venv/bin/python3 -m ingestion.main --strategy $(STRATEGY)

models:
	ollama pull gemma4:latest
	ollama pull nomic-embed-text

run:
	./venv/bin/streamlit run ui/app.py

run-api:
	./venv/bin/uvicorn api.app:app --host 0.0.0.0 --port 8000 --reload

cli:
	./venv/bin/python3 main.py "$(Q)"

docker:
	docker compose up --build

evaluate:
	./venv/bin/python3 -m evaluation.eval_ragas

test:
	./venv/bin/python3 -m pytest

clean:
	rm -rf venv
	find . -type d -name "__pycache__" -exec rm -rf {} +
