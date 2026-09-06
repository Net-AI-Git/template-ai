# logging_dashboard/ — Agent Guide

## Purpose
Build a standalone Plotly HTML dashboard from `LoggingRepository.log_event(...)` JSONL events. The microservice never reads this directory at runtime.

## Contains
- [`build_dashboard.py`](build_dashboard.py) — generates `dashboard.html`.
- `dashboard.html` — generated output; Plotly JS must be embedded. Do not commit it.
- Optional `README.md`.

## Rules
- Read events from [`../logging_audit/audit_log/events.jsonl`](../logging_audit/audit_log/events.jsonl).
- Match the `status`, `process`, `content`, `flow_id`, `trace_id`, and `level` contract in [`../../docs/logging.md`](../../docs/logging.md).
- Write a self-contained HTML file with Plotly embedded. No server, CDN, Streamlit, Grafana, or Loki.
- A log-shape change and its dashboard updates belong in the same change set.

## Forbidden
- No runtime imports from this directory into FastAPI.
- No credentials, tokens, production hostnames, customer PII, or saved query results.
- No invented fields; every charted field must trace to an emitted log event.

## See Also
- [`../../docs/logging.md`](../../docs/logging.md)
- [`../../src/repositories/logging_repository.py`](../../src/repositories/logging_repository.py)
- [`../../.cursor/rules/04-error-and-logging.mdc`](../../.cursor/rules/04-error-and-logging.mdc)
