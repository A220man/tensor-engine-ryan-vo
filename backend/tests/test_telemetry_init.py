"""Tests for OTel tracer provider initialization (supervisor export path)."""
import pytest

from app.core import telemetry
from app.core.config import Settings


class _EndpointSettings(Settings):
    OTEL_EXPORTER_OTLP_ENDPOINT: str = "http://127.0.0.1:4317"
    OTEL_SERVICE_NAME: str = "openshell-backend-test"


class _NoEndpointSettings(Settings):
    OTEL_EXPORTER_OTLP_ENDPOINT: str = ""
    OTEL_SERVICE_NAME: str = "openshell-backend-test"


@pytest.fixture
def restore_telemetry():
    """Restore module-global tracer provider state after each test."""
    previous = telemetry.get_tracer_provider()
    yield
    telemetry._tracer_provider = previous


def test_init_telemetry_registers_batch_span_processor(restore_telemetry, monkeypatch):
    """init_telemetry must add a BatchSpanProcessor when an OTLP endpoint is set.

    Regression: BatchSpanProcessor was referenced but never imported, so any
    configured export path raised NameError.
    """
    monkeypatch.setattr(telemetry, "get_settings", lambda: _EndpointSettings())

    telemetry.init_telemetry()

    provider = telemetry.get_tracer_provider()
    assert provider is not None
    processors = provider._active_span_processor._span_processors
    assert len(processors) == 1
    assert type(processors[0]).__name__ == "BatchSpanProcessor"


def test_init_telemetry_without_endpoint_adds_no_processor(restore_telemetry, monkeypatch):
    """No OTLP endpoint configured -> provider exists with no export processor."""
    monkeypatch.setattr(telemetry, "get_settings", lambda: _NoEndpointSettings())

    telemetry.init_telemetry()

    provider = telemetry.get_tracer_provider()
    assert provider is not None
    processors = provider._active_span_processor._span_processors
    assert len(processors) == 0
