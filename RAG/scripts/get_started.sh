#!/usr/bin/env bash
# Bootstrap and verify the RAG system on macOS/Linux.
# Usage (from the RAG folder):
#   bash scripts/get_started.sh

set -euo pipefail
cd "$(dirname "$0")/.."

echo "=== RAG setup (Unix) ==="

if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "Created .env from .env.example"
  echo "Open .env and set GOOGLE_API_KEY=your_real_key"
  echo "Then re-run: bash scripts/get_started.sh"
  exit 1
fi

if [[ ! -d venv ]]; then
  echo "Creating virtual environment..."
  python3 -m venv venv
fi

echo "Installing project (editable + dev extras)..."
./venv/bin/python -m pip install -U pip
./venv/bin/pip install -e ".[dev]"

echo "Validating configuration..."
./venv/bin/python scripts/check_setup.py

echo "Running end-to-end verification..."
./venv/bin/python scripts/smoke_test.py

echo
echo "Setup complete. Next commands:"
echo "  ./venv/bin/streamlit run ui/app.py"
echo '  ./venv/bin/python main.py "What is GST?"'
