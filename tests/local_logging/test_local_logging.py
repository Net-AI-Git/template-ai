import importlib.util
import json
import logging
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from opentelemetry import trace

from src.repositories.logging_repository import LoggingRepository, configure_local_telemetry


def load_module(module_name, module_path):
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


audit_client = load_module("logging_audit_client", ROOT / "observability" / "logging_audit" / "logging_audit_client.py")
dashboard_builder = load_module("build_dashboard", ROOT / "observability" / "logging_dashboard" / "build_dashboard.py")


def reset_logging_handlers():
    repository_logger = logging.getLogger("logging_repository")
    for log_handler in list(repository_logger.handlers):
        log_handler.close()
        repository_logger.removeHandler(log_handler)


class LocalLoggingTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.events_path = Path(self.temp_dir.name) / "events.jsonl"
        LoggingRepository.events_path = self.events_path
        reset_logging_handlers()

    def tearDown(self):
        reset_logging_handlers()
        self.temp_dir.cleanup()

    def read_records(self):
        records = []
        with self.events_path.open(encoding="utf-8") as events_file:
            for raw_line in events_file:
                stripped_line = raw_line.strip()
                if stripped_line:
                    records.append(json.loads(stripped_line))
        return records

    def test_event_structure(self):
        result = LoggingRepository.log_event(status="STARTING", content={"ok": True}, flow_id="flow-1", level="INFO")
        record = self.read_records()[0]
        self.assertEqual(result, "written")
        self.assertEqual(set(record.keys()), {"time", "event"})
        self.assertEqual(set(record["event"].keys()), {"status", "process", "content", "flow_id", "trace_id", "level"})
        self.assertTrue(record["time"].endswith("Z") or "+00:00" in record["time"])
        self.assertIn("T", record["time"])

    def test_unicode(self):
        LoggingRepository.log_event(status="STARTING", content={"note": "שלום 🚀"}, flow_id="flow-he", level="INFO")
        raw_text = self.events_path.read_text(encoding="utf-8")
        self.assertIn("שלום", raw_text)
        self.assertIn("🚀", raw_text)
        self.assertEqual(self.read_records()[0]["event"]["content"]["note"], "שלום 🚀")

    def test_append(self):
        LoggingRepository.log_event(status="STARTING", content={"n": 1}, flow_id="flow-a", level="INFO")
        LoggingRepository.log_event(status="FINISHED", content={"n": 2}, flow_id="flow-a", level="INFO")
        self.assertEqual(len(self.read_records()), 2)

    def test_process_auto_detected(self):
        def sample_process():
            return LoggingRepository.log_event(status="STARTING", content={}, flow_id="flow-p", level="INFO")
        sample_process()
        self.assertEqual(self.read_records()[0]["event"]["process"], "sample_process")

    def test_trace_id_and_local_telemetry(self):
        LoggingRepository.spans_path = Path(self.temp_dir.name) / "spans.jsonl"
        configure_local_telemetry()
        tracer = trace.get_tracer("local_logging_tests")
        with tracer.start_as_current_span("local_logging_span"):
            LoggingRepository.log_event(status="FINISHED", content={}, flow_id="flow-t", level="INFO")
        trace.get_tracer_provider().force_flush()
        trace_id = self.read_records()[0]["event"]["trace_id"]
        self.assertIsNotNone(trace_id)
        self.assertEqual(len(trace_id), 32)
        self.assertTrue(LoggingRepository.spans_path.exists())
        self.assertGreater(LoggingRepository.spans_path.stat().st_size, 0)
        json.loads(LoggingRepository.spans_path.read_text(encoding="utf-8").splitlines()[0])

    def test_sqlite_queries(self):
        LoggingRepository.log_event(status="STARTING", content={"n": 1}, flow_id="flow-q", level="INFO")
        LoggingRepository.log_event(status="ERROR", content={"n": 2}, flow_id="flow-q", level="ERROR")
        rows = audit_client.run_sql_query("SELECT status, COUNT(*) AS event_count FROM logs GROUP BY status ORDER BY status", events_path=self.events_path)
        counts = {row["status"]: row["event_count"] for row in rows}
        self.assertEqual(counts["ERROR"], 1)
        self.assertEqual(counts["STARTING"], 1)

    def test_missing_empty_corrupt_files(self):
        missing_path = Path(self.temp_dir.name) / "missing.jsonl"
        empty_path = Path(self.temp_dir.name) / "empty.jsonl"
        empty_path.write_text("", encoding="utf-8")
        corrupt_path = Path(self.temp_dir.name) / "corrupt.jsonl"
        corrupt_path.write_text("{not-json}\n", encoding="utf-8")
        self.assertEqual(audit_client.run_sql_query("SELECT * FROM logs", events_path=missing_path), [])
        self.assertEqual(audit_client.run_sql_query("SELECT * FROM logs", events_path=empty_path), [])
        with self.assertRaises(json.JSONDecodeError):
            audit_client.run_sql_query("SELECT * FROM logs", events_path=corrupt_path)

    def test_standalone_html(self):
        LoggingRepository.log_event(status="ERROR", content={"n": 1}, flow_id="flow-d", level="ERROR")
        html_path = Path(self.temp_dir.name) / "dashboard.html"
        dashboard_builder.build_dashboard(events_path=self.events_path, output_path=html_path)
        html_text = html_path.read_text(encoding="utf-8")
        self.assertTrue(html_path.exists())
        self.assertIn("plotly", html_text.lower())
        self.assertIn("</html>", html_text.lower())
        self.assertNotIn('src="https://cdn.plot.ly', html_text)
        self.assertNotIn("src='https://cdn.plot.ly", html_text)


if __name__ == "__main__":
    unittest.main()
