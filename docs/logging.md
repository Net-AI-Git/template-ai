# Local JSONL Logging

Source of truth for how this microservice emits structured logs and inspects them locally. The fixed event shape is produced only by [`logging_repository.py`](../src/repositories/logging_repository.py). No remote log store, Collector, Docker, or network exporter is required.

## Writing events

`LoggingRepository.log_event(...)` appends one UTF-8 JSONL record to [`../observability/logging_audit/audit_log/events.jsonl`](../observability/logging_audit/audit_log/events.jsonl) and flushes immediately. Write failures are printed to stderr and do not raise. The call returns `"written"`. Do not pass `process=` — it is auto-detected from the calling function. `trace_id` is taken from the active OpenTelemetry span when present.

Record shape:

```json
{
  "time": "<UTC ISO-8601>",
  "event": {
    "status": "STARTING | FINISHED | ERROR",
    "process": "<calling function name>",
    "content": "<inputs / outputs / error message>",
    "flow_id": "<flow identifier>",
    "trace_id": "<active OpenTelemetry trace identifier or null>",
    "level": "INFO | ERROR"
  }
}
```

## Querying locally

[`../observability/logging_audit/logging_audit_client.py`](../observability/logging_audit/logging_audit_client.py) loads the JSONL file into an in-memory SQLite database and exposes a view named `logs`. A missing or empty file yields an empty table. Corrupt JSONL fails visibly. Edit `SQL_QUERY` in [`../observability/logging_audit/run_audit.py`](../observability/logging_audit/run_audit.py) and export `audit_<timestamp>.json`.

Count lifecycle statuses:

```sql
SELECT status, COUNT(*) AS event_count
FROM logs
GROUP BY status
```

Trace one flow:

```sql
SELECT time, process, level, trace_id
FROM logs
WHERE flow_id = '<FLOW_ID>'
ORDER BY time
```

Error rate by process:

```sql
SELECT process,
       COUNT(*) AS total,
       SUM(CASE WHEN level = 'ERROR' THEN 1 ELSE 0 END) AS errors
FROM logs
GROUP BY process
```

## Dashboard

[`../observability/logging_dashboard/build_dashboard.py`](../observability/logging_dashboard/build_dashboard.py) writes a standalone `dashboard.html` with Plotly embedded. Open the file in a browser. No server and no internet are required.

## Local telemetry

Optional rich traces use `opentelemetry-api`, `opentelemetry-sdk`, `opentelemetry-exporter-otlp-json-file`, and `opentelemetry-instrumentation-langchain`. Spans are written as JSONL under [`../observability/telemetry/`](../observability/telemetry/). Telemetry is never sent over the network. `service.name` comes from `OTEL_SERVICE_NAME` in [`conts.py`](../src/conts.py).
