"""Offline Ragas evaluation against the live RAG workflow."""

import argparse
import asyncio
import json
from pathlib import Path

from ragas import EvaluationDataset, evaluate
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.llms import LangchainLLMWrapper
from ragas.metrics import (
    answer_relevancy,
    context_precision,
    context_recall,
    faithfulness,
)

from config.settings import settings
from workflows.dependencies import DependencyContainer
from workflows.runner import run_flow

EVAL_DIR = Path(__file__).resolve().parent
DEFAULT_DATASET = EVAL_DIR / "golden_dataset.json"
DEFAULT_OUTPUT = EVAL_DIR / "eval_results.csv"


def load_golden_dataset(path: Path) -> list[dict[str, str]]:
    """Load question and reference-answer pairs."""
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


async def collect_samples(golden_set: list[dict[str, str]]) -> list[dict]:
    """Run each evaluation question through the same boundary used in production."""
    samples = []
    for index, item in enumerate(golden_set):
        question = item["question"]
        print(f"\n=== [{index + 1}/{len(golden_set)}] {question} ===")
        result = await run_flow(question, thread_id=f"eval-{index}")
        samples.append(
            {
                "user_input": question,
                "retrieved_contexts": result.get("context") or [],
                "response": result.get("answer", ""),
                "reference": item["ground_truth"],
            }
        )
    return samples


async def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate the RAG workflow.")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    golden_set = load_golden_dataset(args.dataset)
    print(
        f"Evaluating {len(golden_set)} questions "
        f"(retrieval_mode={settings.retrieval_mode}, "
        f"vector_store={settings.vector_store_type})"
    )
    samples = await collect_samples(golden_set)

    provider = DependencyContainer.get_llm_provider()
    evaluator_llm = LangchainLLMWrapper(provider.get_router_llm())
    evaluator_embeddings = LangchainEmbeddingsWrapper(provider.get_embeddings())

    scores = await asyncio.to_thread(
        evaluate,
        dataset=EvaluationDataset.from_list(samples),
        metrics=[faithfulness, answer_relevancy, context_precision, context_recall],
        llm=evaluator_llm,
        embeddings=evaluator_embeddings,
    )
    print("\n--- Aggregate scores ---")
    print(scores)
    scores.to_pandas().to_csv(args.output, index=False)
    print(f"\nPer-question results written to {args.output}")


if __name__ == "__main__":
    asyncio.run(main())
