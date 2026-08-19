# splunk_audit

Standalone tool to pull logs from Splunk with an SPL query and save them locally, timestamped.

## Setup

1. Copy the env template and fill in real values:
   ```bash
   cp .env.example .env
   ```
   ```
   SPLUNK_AUDIT_MONITOR_URL=https://<splunk-host>:8089/services/search/jobs
   SPLUNK_AUDIT_MONITOR_TOKEN=<your-bearer-token>
   SPLUNK_INDEX=<your-index>
   ```

## Usage

1. Open [`run_audit.py`](run_audit.py) and edit `SPL_FILTER` with what you want to pull. The index comes from `SPLUNK_INDEX` in `.env`.
2. Run it **from inside this folder**:
   ```bash
   cd project/splunk_audit
   python run_audit.py
   ```
3. The result is written to `audit_log/audit_<YYYYMMDD_HHMMSS>.json`. Previous pulls are never overwritten.

## Writing the filter

`SPLUNK_INDEX` (from `.env`) is always prepended (`search index=<SPLUNK_INDEX> ...`), so you never pull from another index by accident. You edit only `SPL_FILTER` — everything after the index: filtering, time range, aggregation.

| Goal | SPL_FILTER |
|---|---|
| One flow (debug) | `flow_id="abc-123" \| spath` |
| Errors, last 24h | `earliest=-24h latest=now \| spath \| search status=ERROR` |
| Exact time range | `earliest="07/20/2026:00:00:00" latest="07/27/2026:00:00:00" \| spath` |
| Aggregate by process | `\| spath \| stats count by process` |

Rules:
- Events are logged as nested JSON, so `status` / `process` / `flow_id` / `content` live inside the `_raw` payload. Add `\| spath` to explode them into fields **before** you filter or `stats` on them (`\| spath \| search status=ERROR`). Without `spath`, only bare text terms in the base search match.
- Time range lives in `SPL_FILTER` (`earliest=/latest=`). Omit it and Splunk uses the token default (often *All time*).
- Need a generating command (`\| tstats`) instead of the default `search index=...`? Pass a full SPL string straight to `pull_audit_logs(...)` and skip the `SPLUNK_INDEX`/`SPL_FILTER` prefix.

## Notes

- The client waits up to 60s for the job to finish. A heavy query over a huge range may return partial/empty results without an error — narrow the range.
- `.env` and everything under `audit_log/` (except `.gitkeep`) are git-ignored.
- Do not edit [`splunk_audit_client.py`](splunk_audit_client.py) — it is the frozen core. See [`AGENTS.md`](AGENTS.md).
