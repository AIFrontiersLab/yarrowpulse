"""Observability: structured logs, trace spans, metrics, health checks."""

from preference_optimization_lab.observability.health import HealthRegistry
from preference_optimization_lab.observability.logging import get_logger
from preference_optimization_lab.observability.metrics import MetricsRegistry
from preference_optimization_lab.observability.tracing import Tracer

__all__ = ["HealthRegistry", "MetricsRegistry", "Tracer", "get_logger"]
