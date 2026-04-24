.PHONY: run docker setup clean models

help:
	@echo "RAG System Commands:"
	@echo "  make run      - Run locally (requires venv)"
	@echo "  make docker   - Run using Docker Compose"
	@echo "  make setup    - Install local dependencies"
	@echo "  make models   - Pull required Ollama models"
	@echo "  make clean    - Remove __pycache__ and venv"

setup:
	python3 -m venv venv
	./venv/bin/pip install -r requirements.txt

models:
	ollama pull qwen2.5:7b
	ollama pull nomic-embed-text

run:
	./venv/bin/streamlit run frontend/streamlit_app.py

docker:
	docker compose up --build

clean:
	rm -rf venv
	find . -type d -name "__pycache__" -exec rm -rf {} +
