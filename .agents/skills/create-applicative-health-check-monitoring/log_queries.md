# Local SQL Queries — <PROJECT_DISPLAY_NAME> Health Alerts

These queries detect dependency health-check failures from `LoggingRepository.log_event` JSONL events loaded into the SQLite `logs` view. They cover both `/applicative-health-check` and `/redis-queues-check` because probe failures use a `process` value matching `is_healthy%`.

Assumptions:
- Events are loaded from `observability/logging_audit/audit_log/events.jsonl`.
- The `logs` view columns are `time`, `status`, `process`, `content`, `flow_id`, `trace_id`, `level`.

## Alert — `<ALERT_NAME>`

**Trigger**: any health-check ERROR event from `<microservice_slug>`.

```sql
SELECT process, COUNT(*) AS count
FROM logs
WHERE level = 'ERROR'
  AND process LIKE 'is_healthy%'
GROUP BY process
HAVING COUNT(*) > 0
ORDER BY count DESC
```

**Alert condition**: trigger if `count >= 1` for any row.

## Bonus Alert (optional) — Application Down

Detect when the service produced no logs.

```sql
SELECT COUNT(*) AS count
FROM logs
HAVING COUNT(*) = 0
```

**Alert condition**: trigger if `count = 0`.

## Sample event body

```json
{
  "status": "ERROR",
  "level": "ERROR",
  "process": "is_healthy",
  "content": {
    "error": "ConnectionError('Cannot connect to redis-host:6379')",
    "queue_id": "<REDIS_QUEUE_CONST_NAME>"
  },
  "flow_id": "9b5c-..."
}
```
