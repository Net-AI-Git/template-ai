# Local JSONL logging

## Goal
Verify local JSONL event shape, Unicode, append, process/trace_id, SQLite audit queries, missing/empty/corrupt files, standalone Plotly HTML, and local telemetry files.

## Scope
- `src/repositories/logging_repository.py`
- `observability/logging_audit/logging_audit_client.py`
- `observability/logging_dashboard/build_dashboard.py`

## How to run
uv sync --frozen
uv run python -m unittest tests.local_logging.test_local_logging

## Inputs
Temporary JSONL files created by the tests. No production data.

## Expected outcome
All tests pass. Missing/empty files yield empty `logs`. Corrupt JSONL raises. Dashboard HTML embeds Plotly without a remote script URL.

## Status
Active — 2026-09-06
