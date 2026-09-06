import json
import sqlite3
from datetime import datetime
from pathlib import Path

EVENTS_PATH = Path(__file__).resolve().parent / "audit_log" / "events.jsonl"
AUDIT_LOG_DIR = Path(__file__).resolve().parent / "audit_log"


def load_events_into_sqlite(events_path):
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.execute("CREATE TABLE events (time TEXT, status TEXT, process TEXT, content TEXT, flow_id TEXT, trace_id TEXT, level TEXT)")
    connection.execute("CREATE VIEW logs AS SELECT * FROM events")
    if not events_path.exists() or events_path.stat().st_size == 0:
        return connection
    with events_path.open(encoding="utf-8") as events_file:
        for raw_line in events_file:
            stripped_line = raw_line.strip()
            if not stripped_line:
                continue
            record = json.loads(stripped_line)
            event = record["event"]
            connection.execute("INSERT INTO events VALUES (?, ?, ?, ?, ?, ?, ?)", (record["time"], event.get("status"), event.get("process"), json.dumps(event.get("content"), ensure_ascii=False, default=str), event.get("flow_id"), event.get("trace_id"), event.get("level")))
    connection.commit()
    return connection


def run_sql_query(query, events_path=None):
    connection = load_events_into_sqlite(events_path or EVENTS_PATH)
    result_rows = [dict(result_row) for result_row in connection.execute(query).fetchall()]
    connection.close()
    return result_rows


def write_audit_file(result_rows, audit_log_dir=None):
    output_dir = audit_log_dir or AUDIT_LOG_DIR
    output_dir.mkdir(parents=True, exist_ok=True)
    audit_file_path = output_dir / f"audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    audit_file_path.write_text(json.dumps(result_rows, ensure_ascii=False, indent=2), encoding="utf-8")
    return audit_file_path


def pull_audit_logs(query, events_path=None, audit_log_dir=None):
    print(f"STARTING pull_audit_logs, query: {query}")
    audit_file_path = write_audit_file(run_sql_query(query, events_path=events_path), audit_log_dir=audit_log_dir)
    print(f"FINISHED pull_audit_logs, file: {audit_file_path}")
    return audit_file_path
