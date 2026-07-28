"""Runs Streamlit calls to run_flow() on a dedicated background event loop."""

import asyncio
from threading import Thread

from workflows.runner import run_flow
from workflows.state import AgentState


class SyncFlowRunner:
    """Own one background event loop and submit async workflow calls to it."""

    def __init__(self) -> None:
        self._loop = asyncio.new_event_loop()
        self._thread = Thread(target=self._serve_loop, daemon=True)
        self._thread.start()

    def _serve_loop(self) -> None:
        asyncio.set_event_loop(self._loop)
        self._loop.run_forever()

    def run(self, question: str, thread_id: str | None = None) -> AgentState:
        future = asyncio.run_coroutine_threadsafe(
            run_flow(question, thread_id=thread_id),
            self._loop,
        )
        return future.result()
