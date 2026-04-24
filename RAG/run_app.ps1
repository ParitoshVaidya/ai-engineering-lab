# --- 1. Project Setup ---
$VENV_NAME = "venv"

Write-Host "🚀 Starting RAG Agent Setup..." -ForegroundColor Cyan

# --- 2. Check for Ollama (The Engine) ---
if (!(Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Error: Ollama is not installed. Please install it from ollama.com" -ForegroundColor Red
    exit
}

# --- 3. Virtual Environment Logic ---
if (!(Test-Path $VENV_NAME)) {
    Write-Host "📦 Creating virtual environment..." -ForegroundColor Yellow
    python -m venv $VENV_NAME
} else {
    Write-Host "✅ Virtual environment already exists." -ForegroundColor Green
}

# Activate the environment
# Note: Windows uses a different activation path than Linux
. \$VENV_NAME\Scripts\Activate.ps1

# --- 4. Install Dependencies ---
Write-Host "📥 Installing/Updating requirements..." -ForegroundColor Cyan
python -m pip install --upgrade pip
pip install -r requirements.txt

# --- 5. Pre-run Model Check ---
Write-Host "🧠 Ensuring AI models are available locally..." -ForegroundColor Cyan
ollama pull qwen2.5:7b
ollama pull nomic-embed-text

# --- 6. Launch App ---
Write-Host "🏁 Launching Streamlit..." -ForegroundColor Green
python -m streamlit run frontend/streamlit_app.py