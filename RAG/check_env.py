"""
check_env.py
------------
Quick health-check script to verify that the local environment
(Python packages and Ollama models) is properly set up.
"""

import importlib.metadata
import shutil
import subprocess


def get_version(package_name):
    try:
        return importlib.metadata.version(package_name)
    except importlib.metadata.PackageNotFoundError:
        return "Not Installed"


def check_ollama():
    """Verify Ollama is installed and required models are available."""
    if not shutil.which("ollama"):
        print("❌ Ollama is not installed. Please install it from https://ollama.com")
        return

    print("✅ Ollama is installed.")

    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True, text=True, timeout=10
        )
        models = result.stdout
        required = ["qwen2.5:7b", "nomic-embed-text"]
        for model in required:
            if model in models:
                print(f"  ✅ Model available: {model}")
            else:
                print(f"  ⚠️  Model missing: {model} — run: ollama pull {model}")
    except Exception as e:
        print(f"⚠️  Could not query Ollama models: {e}")


if __name__ == "__main__":
    print("--- Environment Health Check ---\n")

    # Python packages
    print(f"LangGraph version:        {get_version('langgraph')}")
    print(f"LangChain-Chroma version: {get_version('langchain-chroma')}")
    print(f"Streamlit version:        {get_version('streamlit')}")
    print()

    # Ollama
    check_ollama()

    print("\n✅ Environment check complete.")