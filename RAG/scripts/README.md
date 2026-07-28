# Scripts

Setup and verification utilities. Keep application logic in packages under `RAG/`.

| Script | Purpose |
|---|---|
| `get_started.ps1` | Windows: install dependencies and verify the end-to-end path |
| `get_started.sh` | macOS/Linux: install dependencies and verify the end-to-end path |
| `check_setup.py` | Validate Python version, package install, `.env`, and LLM readiness |
| `smoke_test.py` | Run one GST query through `run_flow()` |

From the `RAG/` directory on Windows:

```powershell
.\scripts\get_started.ps1
```
