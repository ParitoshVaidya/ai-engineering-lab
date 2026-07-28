# Architecture

## Application boundary

Every interface enters the system through one async function:

```python
await workflows.runner.run_flow(question, thread_id)
```

| Interface | How it calls `run_flow` |
|---|---|
| FastAPI | `await` in the request handler |
| CLI | `asyncio.run(...)` |
| Streamlit | `ui.sync_runner.SyncFlowRunner` (dedicated background event loop) |
| Evaluation | `await` inside the offline evaluation runner |

Keeping a single boundary prevents the API, UI, and CLI from diverging in business logic.

## Package responsibilities

```text
api / ui / CLI / evaluation
            │
            ▼
     workflows.runner
            │
            ▼
      workflows.rag
       ┌────┴────┐
       ▼         ▼
    agents      tools
       │         │
       ▼         ▼
      llm    vectorstores
            │
            ▼
          config
```

| Package | Responsibility |
|---|---|
| `agents/` | Graph node logic: input guard, generation, answer grading |
| `tools/` | Retrieval strategies and semantic cache |
| `workflows/` | Graph wiring, state, dependency composition, execution |
| `llm/` | LLM provider interface and concrete adapters |
| `vectorstores/` | Vector store interface, adapters, and repository |
| `config/` | Validated settings loaded from the environment |
