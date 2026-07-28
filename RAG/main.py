"""CLI entry point for the RAG workflow."""

import argparse
import asyncio

from workflows.runner import run_flow


async def _main() -> None:
    parser = argparse.ArgumentParser(description="Ask the RAG workflow a question.")
    parser.add_argument("question", help="Question to answer")
    parser.add_argument("--thread-id", default=None, help="Optional conversation ID")
    args = parser.parse_args()

    result = await run_flow(args.question, thread_id=args.thread_id)
    print(result.get("answer", "No answer generated."))


if __name__ == "__main__":
    asyncio.run(_main())
