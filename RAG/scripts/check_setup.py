"""
check_setup.py
--------------
Validates Python, package install, environment configuration, and LLM readiness.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _ok(message: str) -> None:
    print(f"  OK  {message}")


def _fail(message: str) -> None:
    print(f" FAIL {message}")


def _warn(message: str) -> None:
    print(f" WARN {message}")


def check_python() -> bool:
    version = sys.version_info
    if version < (3, 11):
        _fail(f"Python {version.major}.{version.minor} found. Need 3.11+.")
        return False
    _ok(f"Python {version.major}.{version.minor}.{version.micro}")
    return True


def check_package_imports() -> bool:
    try:
        import fastapi  # noqa: F401
        import langgraph  # noqa: F401
        from config.settings import settings  # noqa: F401
    except ImportError as exc:
        _fail(f"Project not installed ({exc}). Run: pip install -e \".[dev]\"")
        return False
    _ok("Project packages import correctly")
    return True


def check_env_file() -> None:
    env_path = ROOT / ".env"
    if env_path.exists():
        _ok(f".env found at {env_path}")
    else:
        _warn(".env not found. Copy .env.example to .env and set GOOGLE_API_KEY for the cloud path.")


def _ollama_models() -> set[str]:
    if not shutil.which("ollama"):
        return set()
    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
    except Exception:
        return set()
    lines = result.stdout.splitlines()[1:]
    return {line.split()[0] for line in lines if line.strip()}


def check_llm_provider() -> bool:
    from config.settings import settings

    print(f"\nActive LLM provider: {settings.llm_provider_name}")
    print(f"Vector store: {settings.vector_store_type}")
    print(f"Retrieval mode: {settings.retrieval_mode}")

    if settings.llm_provider_name == "gemini":
        _ok("GOOGLE_API_KEY is set — using Gemini")
        return True

    _warn("No GOOGLE_API_KEY — falling back to local Ollama")
    if not shutil.which("ollama"):
        _fail("Ollama is not installed. Install from https://ollama.com or set GOOGLE_API_KEY.")
        return False
    _ok("Ollama binary found")

    models = _ollama_models()
    required = {settings.ollama_model, settings.ollama_embed_model}
    missing = sorted(required - models)
    if missing:
        for model in missing:
            _fail(f"Missing model: {model}")
            print(f"       Fix: ollama pull {model}")
        return False

    for model in sorted(required):
        _ok(f"Model available: {model}")
    return True


def main() -> int:
    print("=== RAG setup check ===\n")
    checks = [
        check_python(),
        check_package_imports(),
    ]
    check_env_file()
    checks.append(check_llm_provider())

    print("\n=== Next steps ===")
    if all(checks):
        print("Configuration looks valid. Example query:")
        print('  python main.py "What is GST?"')
        return 0

    print("Setup is incomplete. Recommended path:")
    print("  1. cp .env.example .env")
    print("  2. Set GOOGLE_API_KEY in .env")
    print('  3. pip install -e ".[dev]"')
    print('  4. python main.py "What is GST?"')
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
