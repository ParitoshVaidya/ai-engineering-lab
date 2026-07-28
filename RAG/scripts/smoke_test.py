"""
smoke_test.py
-------------
Runs one GST question through run_flow() to verify the end-to-end path.
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


async def main() -> int:
    from workflows.runner import run_flow

    question = "What is GST?"
    print(f"Asking: {question}")
    result = await run_flow(question, thread_id="smoke-test")
    answer = result.get("answer", "")
    print("\n--- Answer ---")
    print(answer or "(empty)")
    print("\n--- Context chunks ---")
    for index, chunk in enumerate(result.get("context") or [], start=1):
        print(f"[{index}] {chunk[:180]}...")

    if not answer:
        print("\nVerification failed: no answer returned.")
        return 1
    print("\nVerification passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
