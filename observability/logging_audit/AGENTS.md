# logging_audit — Agent Guide

> Standalone local-log audit tool. It reads JSONL events and does not use FastAPI or any remote log store.

## Purpose
Load `audit_log/events.jsonl` into in-memory SQLite, expose a `logs` view, run SQL, and write a timestamped JSON file without overwriting previous pulls.

## Interface
- Edit `SQL_QUERY` only in [`run_audit.py`](run_audit.py).
- Call only `pull_audit_logs(query)` from [`logging_audit_client.py`](logging_audit_client.py).
- Keep all filtering and time logic in SQL; the client remains query-agnostic.
- Missing or empty `events.jsonl` returns an empty `logs` table. Corrupt JSONL must fail visibly.

## Hard Rules
- Do not wire this tool into `src` or FastAPI.
- Do not change the timestamped, non-overwriting output behavior.
- Never commit generated files under `audit_log/`.
- Use stdlib `json`, `pathlib`, and `sqlite3` only. No DuckDB, remote log stores, or network exporters.
