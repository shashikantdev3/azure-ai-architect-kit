"""Traces: follow one question through the system, step by step, with the time of each step.

`configure` sends telemetry to Application Insights. It must run BEFORE FastAPI is imported,
because the instrumentation replaces the FastAPI class: an app that already exists is not
traced. That is why src/api/app/__init__.py calls it.

`trace_service` and `record` are for your own computer: they show the same kind of trace
without Azure. See modules/10-observability.
"""

from __future__ import annotations

import logging
import os
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field

from .rag import RagService

log = logging.getLogger("fernhollow.telemetry")


def configure() -> bool:
    """Send traces, logs and metrics to Application Insights, if it is configured."""
    if not os.environ.get("APPLICATIONINSIGHTS_CONNECTION_STRING"):
        return False
    try:
        from azure.monitor.opentelemetry import configure_azure_monitor
    except ImportError:  # optional in local and test runs
        log.warning("azure-monitor-opentelemetry is not installed; telemetry is off")
        return False
    configure_azure_monitor(logger_name="fernhollow")
    return True


class _Step:
    """Wraps one part of the service and puts a span around one of its methods."""

    def __init__(self, inner: object, method: str, name: str, describe: Callable) -> None:
        self._inner, self._method, self._name, self._describe = inner, method, name, describe

    def __getattr__(self, attribute: str):
        value = getattr(self._inner, attribute)
        if attribute != self._method:
            return value

        def traced(*args, **kwargs):
            from opentelemetry import trace

            with trace.get_tracer("fernhollow").start_as_current_span(self._name) as span:
                result = value(*args, **kwargs)
                # Counts and names only. Never put the question or the answer on a span.
                span.set_attributes(self._describe(result))
                return result

        return traced


def trace_service(rag: RagService) -> RagService:
    """A copy of the service in which each step has its own span."""
    return RagService(
        _Step(rag.chat, "complete", "write answer", lambda r: {"model": r.model}),
        _Step(rag.embedder, "embed", "embed question", lambda r: {"vectors": len(r)}),
        _Step(rag.retriever, "search", "search index", lambda r: {"hits": len(r)}),
        top_k=rag.top_k,
        min_score=rag.min_score,
        max_question_chars=rag.max_question_chars,
    )


@dataclass
class Recorded:
    name: str
    ms: float
    details: dict
    error: str = ""
    children: list[Recorded] = field(default_factory=list)

    def lines(self, indent: str = "") -> list[str]:
        details = "  ".join(f"{key}={value}" for key, value in self.details.items())
        end = f"  ERROR {self.error}" if self.error else ""
        name = f"{indent}{self.name}"
        lines = [f"{name:<26} {self.ms:>8.1f} ms  {details}{end}".rstrip()]
        for child in self.children:
            lines += child.lines(f"{indent}  ")
        return lines


def _recorded(span) -> Recorded:
    failed = span.status.status_code.name == "ERROR"
    ms = (span.end_time - span.start_time) / 1e6
    return Recorded(
        span.name,
        ms,
        dict(span.attributes or {}),
        (span.status.description or "failed") if failed else "",
    )


@contextmanager
def record(name: str) -> Iterator[list[Recorded]]:
    """Trace everything inside the block. The list holds one tree when the block has ended."""
    from opentelemetry import trace
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import SimpleSpanProcessor
    from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

    exporter = InMemorySpanExporter()
    if not isinstance(trace.get_tracer_provider(), TracerProvider):
        trace.set_tracer_provider(TracerProvider())
    trace.get_tracer_provider().add_span_processor(SimpleSpanProcessor(exporter))
    trees: list[Recorded] = []
    try:
        with trace.get_tracer("fernhollow").start_as_current_span(name):
            yield trees
    finally:
        spans = sorted(exporter.get_finished_spans(), key=lambda s: s.start_time)
        nodes = {span.context.span_id: _recorded(span) for span in spans}
        # Link after all nodes exist: a parent and its child can start in the same clock tick.
        for span in spans:
            parent = nodes.get(span.parent.span_id) if span.parent else None
            (parent.children if parent else trees).append(nodes[span.context.span_id])
        exporter.shutdown()
