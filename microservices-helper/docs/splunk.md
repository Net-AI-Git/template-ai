# Splunk Integration — Offline (Disconnected) Environments

Source of truth for how this microservice talks to Splunk without internet access. It documents the ingestion (pushing logs) and querying (pulling data) conventions used by [`splunk_repository.py`](../src/repositories/splunk_repository.py). All examples match the fields that repository actually emits — do not invent a different field shape.

## Chapter 1: Sending Logs via HTTP Event Collector (HEC)

HEC is Splunk's API for receiving JSON events. This service pushes every `STARTING` / `FINISHED` / `ERROR` status through it.

### HEC Fundamental Rules
- **Endpoint:** `https://<SPLUNK_HOST>:<HEC_PORT>/services/collector/event` (default HEC port `8088`). Configured via the `SPLUNK_HEC_URL` env var.
- **Authentication:** HTTP header `Authorization: Splunk <SPLUNK_TOKEN>` — the literal word `Splunk` before the token, NOT `Bearer`. Token comes from the `SPLUNK_TOKEN` env var, never hardcoded.
- **Payload structure:** the JSON body wraps the actual log inside an `event` key, alongside `index` (`SPLUNK_INDEX`), `sourcetype` (`SPLUNK_APP_NAME` from [`conts.py`](../src/conts.py)) and `time`.
- **Self-signed certs:** internal Splunk uses self-signed SSL, so requests are sent with `verify=False`.

### The event contract
Every log event emitted by `SplunkRepository.log_event(...)` has exactly these fields:

```json
{
  "status":   "STARTING | FINISHED | ERROR",
  "process":  "<calling function name>",
  "content":  "<inputs / outputs / error message>",
  "flow_id":  "<flow identifier>",
  "trace_id": "<optional trace identifier>"
}
```

- `status` — one of `STARTING`, `FINISHED`, `ERROR` (no intermediate statuses).
- `process` — the calling function name (auto-filled from the stack).
- `content` — for `STARTING` / `FINISHED` pass `task_data`; for `ERROR` pass `{"error": repr(err), "task_data": task_data}`.
- `flow_id` — the per-request identifier threaded through every layer.

Sending is wrapped in a retry loop (up to 3 attempts) so a transient Splunk outage does not lose the event. See [`splunk_repository.py`](../src/repositories/splunk_repository.py) for the reference implementation — do not duplicate the HEC POST logic elsewhere.

## Chapter 2: Querying Data via REST API (SPL)

When the service needs to make decisions from historical data, it runs an SPL query against Splunk's search REST API. See `get_data_from_splunk` in [`splunk_repository.py`](../src/repositories/splunk_repository.py).

### REST Fundamental Rules
- **Endpoint:** `https://<SPLUNK_HOST>:<MGMT_PORT>/services/search/v2/jobs` (management port `8089`, NOT the HEC port). Configured via `SPLUNK_MONITOR_URL`.
- **Authentication:** `Authorization: Bearer <SPLUNK_MONITOR_TOKEN>` for the search API.
- **Create → poll → fetch:** POST the search to create a job (returns a `sid`), poll the job's `dispatchState` until `DONE`, then GET `<job>/results` with `output_mode=json` and `count=0` (all rows).
- **Output mode:** always `output_mode=json` so results parse directly into dicts.

## Chapter 3: SPL for Dashboards (spath)

Because logs are sent via HEC with the payload under the `event` field as JSON, dashboards extract nested values with the `spath` command. Scope every query to the service's `index` and `sourcetype` (`SPLUNK_APP_NAME`) — never `index=*` / `sourcetype=*`.

### Example: count STARTING / FINISHED / ERROR in the last 24 hours
```
index="<SPLUNK_INDEX>" sourcetype="<SPLUNK_APP_NAME>"
| spath input=event path=status output=event_status
| stats count by event_status
```

### Example: trace a single flow end-to-end
```
index="<SPLUNK_INDEX>" sourcetype="<SPLUNK_APP_NAME>"
| spath input=event path=flow_id output=flow
| search flow="<the flow_id>"
| spath input=event path=process output=step
| table _time, step, event_status
```

### Example: error rate per process
```
index="<SPLUNK_INDEX>" sourcetype="<SPLUNK_APP_NAME>"
| spath input=event path=process output=step
| spath input=event path=status output=event_status
| stats count(eval(event_status="ERROR")) as errors, count as total by step
```

## Best Practices
- **Separation of concerns:** one path pushes data up (HEC, `log_event`), another pulls data for decisions (search REST, `get_data_from_splunk`). Keep them distinct.
- **Timeouts:** every HEC / search request runs with an explicit timeout so the service never hangs on an overloaded Splunk.
- **No secrets in code:** hosts, tokens and index names come from env vars (`SPLUNK_*`) and `conts.py` — never hardcoded literals.
- **Dashboards track code:** when a log's field shape changes, update the dashboards that read it in the same change set (see [`.claude/rules/23-splunk-dashboard.md`](../../.claude/rules/23-splunk-dashboard.md)).
