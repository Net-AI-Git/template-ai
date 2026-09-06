import json
from collections import Counter
from pathlib import Path

import plotly.graph_objects as go
from plotly.subplots import make_subplots

EVENTS_PATH = Path(__file__).resolve().parents[1] / "logging_audit" / "audit_log" / "events.jsonl"
OUTPUT_PATH = Path(__file__).resolve().parent / "dashboard.html"


def load_event_records(events_path):
    records = []
    if not events_path.exists() or events_path.stat().st_size == 0:
        return records
    with events_path.open(encoding="utf-8") as events_file:
        for raw_line in events_file:
            stripped_line = raw_line.strip()
            if stripped_line:
                records.append(json.loads(stripped_line))
    return records


def build_dashboard_figure(records):
    status_counts = Counter(record["event"].get("status") or "UNKNOWN" for record in records)
    level_counts = Counter(record["event"].get("level") or "UNKNOWN" for record in records)
    error_process_counts = Counter(record["event"].get("process") or "UNKNOWN" for record in records if record["event"].get("status") == "ERROR" or record["event"].get("level") == "ERROR")
    figure = make_subplots(rows=2, cols=2, subplot_titles=("Status counts", "Events over time", "Errors by process", "Level counts"))
    figure.add_trace(go.Bar(x=list(status_counts.keys()), y=list(status_counts.values()), name="status"), row=1, col=1)
    figure.add_trace(go.Scatter(x=[record.get("time") for record in records], y=list(range(1, len(records) + 1)), mode="lines+markers", name="events"), row=1, col=2)
    figure.add_trace(go.Bar(x=list(error_process_counts.keys()), y=list(error_process_counts.values()), name="errors"), row=2, col=1)
    figure.add_trace(go.Bar(x=list(level_counts.keys()), y=list(level_counts.values()), name="level"), row=2, col=2)
    figure.update_layout(title="Local logging dashboard", showlegend=False)
    return figure


def build_dashboard(events_path=None, output_path=None):
    dashboard_output_path = output_path or OUTPUT_PATH
    dashboard_output_path.parent.mkdir(parents=True, exist_ok=True)
    figure = build_dashboard_figure(load_event_records(events_path or EVENTS_PATH))
    figure.write_html(str(dashboard_output_path), include_plotlyjs=True, full_html=True)
    return dashboard_output_path


if __name__ == "__main__":
    build_dashboard()
