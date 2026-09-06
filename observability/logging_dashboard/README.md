# logging_dashboard

Builds a standalone Plotly HTML dashboard from local JSONL events. Open `dashboard.html` in a browser. No server and no internet are required.

## Usage

```bash
uv run python observability/logging_dashboard/build_dashboard.py
```

The builder reads [`../logging_audit/audit_log/events.jsonl`](../logging_audit/audit_log/events.jsonl) and writes `dashboard.html` in this directory with Plotly embedded (`include_plotlyjs=True`).
