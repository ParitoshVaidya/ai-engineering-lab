import pytest

import workflows.runner as runner


class FakeCache:
    def __init__(self):
        self.value = None

    async def get(self, question):
        return self.value

    async def set(self, question, response):
        self.value = response


class FakeGraph:
    async def ainvoke(self, state, config):
        return {
            **state,
            "answer": "grounded answer",
            "context": ["source"],
            "in_scope": True,
            "is_valid": True,
        }


@pytest.mark.asyncio
async def test_run_flow_uses_async_graph_and_cache(monkeypatch) -> None:
    cache = FakeCache()
    monkeypatch.setattr(runner, "get_semantic_cache", lambda: cache)
    monkeypatch.setattr(runner, "graph", FakeGraph())

    result = await runner.run_flow("  What is GST?  ", thread_id="test")

    assert result["question"] == "What is GST?"
    assert cache.value == result


@pytest.mark.asyncio
async def test_run_flow_rejects_empty_question() -> None:
    with pytest.raises(ValueError, match="must not be empty"):
        await runner.run_flow("   ")
