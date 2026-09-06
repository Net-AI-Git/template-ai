---
name: create-logging-tech-dashboard
description: Build or review a standalone Plotly HTML dashboard from emitted LoggingRepository.log_event JSONL events. Enforces local-file, embedded-JS, and UX rules under observability/logging_dashboard.
---

# create-logging-tech-dashboard

## Purpose

Create or review a standalone Plotly dashboard under [`observability/logging_dashboard/`](../../../observability/logging_dashboard) using events already emitted by `LoggingRepository.log_event(...)`. The skill reads instrumentation and manages dashboard artifacts only; it never changes application code, probes, or endpoints.

## Required Input

- Target dashboard output path. Default to `observability/logging_dashboard/dashboard.html`.
- Dashboard purpose and requested KPIs.

Ask one focused question if any required value is unknown.

## Procedure

### Step 1 — Discover the emitted fields
- Read every relevant `LoggingRepository.log_event(...)` call and inventory `status`, `content.*`, `flow_id`, and `trace_id`.
- Every dashboard field must trace to emitted code.

### Step 2 — Plan the charts
- Read [`observability/logging_audit/audit_log/events.jsonl`](../../../observability/logging_audit/audit_log/events.jsonl).
- Use `status`, `process`, `level`, `flow_id`, `trace_id`, and `time` from the JSONL contract in [`docs/logging.md`](../../../docs/logging.md).

### Step 3 — Write the dashboard
- Generate HTML with Plotly embedded (`include_plotlyjs=True`).
- Do not require a server, CDN, or internet.
- Never embed credentials, production endpoints, saved results, or PII.

### Step 4 — Verify
- Confirm the HTML contains Plotly JS inline and has no remote script URL.
- Report created files and requested KPIs that lack backing fields.

## Hard Prohibitions

- Do not invent fields.
- Do not modify application code or `logging_repository.py`.
- Do not write dashboard artifacts outside `observability/logging_dashboard/` unless the user specifies another path.
- Do not use Streamlit, Grafana, Loki, DuckDB, or a network exporter.
