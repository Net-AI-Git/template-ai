# logging_audit

Standalone tool that loads local JSONL events into an in-memory SQLite database and exports a timestamped JSON audit file. No server, collector, or network is required.

## Usage

1. Edit `SQL_QUERY` in [`run_audit.py`](run_audit.py).
2. Run `python run_audit.py` from this directory.
3. Read `audit_log/audit_<YYYYMMDD_HHMMSS>.json`.

Events are read from [`audit_log/events.jsonl`](audit_log/events.jsonl), written by `LoggingRepository.log_event(...)`. A missing or empty file yields an empty `logs` view. Corrupt JSONL fails visibly.

The client exposes a SQLite view named `logs` with columns `time`, `status`, `process`, `content`, `flow_id`, `trace_id`, `level`. Keep filtering in `SQL_QUERY`; the client stays query-agnostic.

Examples:

| Goal | SQL_QUERY |
|---|---|
| Errors | `SELECT * FROM logs WHERE level = 'ERROR' ORDER BY time DESC LIMIT 500` |
| One flow | `SELECT * FROM logs WHERE flow_id = 'abc-123' ORDER BY time` |
| Count by process | `SELECT process, COUNT(*) AS event_count FROM logs GROUP BY process` |

Do not wire this tool into `src` or FastAPI.
