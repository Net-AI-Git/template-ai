import inspect
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

from opentelemetry import trace

from ..conts import OTEL_SERVICE_NAME

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


def write_jsonl_record(record):
    events_path = LoggingRepository.events_path
    events_path.parent.mkdir(parents=True, exist_ok=True)
    repository_logger = logging.getLogger("logging_repository")
    resolved_events_path = str(events_path.resolve())
    matching_handler = None
    for log_handler in repository_logger.handlers:
        if isinstance(log_handler, logging.FileHandler) and log_handler.baseFilename == resolved_events_path:
            matching_handler = log_handler
    if matching_handler is None:
        for log_handler in list(repository_logger.handlers):
            log_handler.close()
            repository_logger.removeHandler(log_handler)
        file_handler = logging.FileHandler(events_path, encoding="utf-8")
        file_handler.setFormatter(logging.Formatter("%(message)s"))
        repository_logger.addHandler(file_handler)
        repository_logger.setLevel(logging.INFO)
        repository_logger.propagate = False
    repository_logger.info(json.dumps(record, default=str, ensure_ascii=False))
    for log_handler in repository_logger.handlers:
        log_handler.flush()


def configure_local_telemetry():
    try:
        from opentelemetry.exporter.otlp.json.file import FileSpanExporter
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import SimpleSpanProcessor
        LoggingRepository.spans_path.parent.mkdir(parents=True, exist_ok=True)
        tracer_provider = TracerProvider(resource=Resource.create({"service.name": OTEL_SERVICE_NAME}))
        tracer_provider.add_span_processor(SimpleSpanProcessor(FileSpanExporter(str(LoggingRepository.spans_path))))
        trace.set_tracer_provider(tracer_provider)
        from opentelemetry.instrumentation.langchain import LangchainInstrumentor
        LangchainInstrumentor().instrument()
    except Exception as err:
        print(f"ERROR configure_local_telemetry, error: {repr(err)}", file=sys.stderr)


class LoggingRepository:
    events_path = REPOSITORY_ROOT / "observability" / "logging_audit" / "audit_log" / "events.jsonl"
    spans_path = REPOSITORY_ROOT / "observability" / "telemetry" / "spans.jsonl"

    @staticmethod
    def log_event(status, process=None, content=None, flow_id=None, trace_id=None, level=None):
        try:
            process = process or inspect.stack()[1].function
            span_context = trace.get_current_span().get_span_context()
            trace_id = trace_id or (format(span_context.trace_id, "032x") if span_context.is_valid else None)
            event = {"status": status, "process": process, "content": content, "flow_id": flow_id, "trace_id": trace_id, "level": level}
            write_jsonl_record({"time": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"), "event": event})
        except Exception as err:
            print(f"ERROR log_event, error: {repr(err)}", file=sys.stderr)
        return "written"
