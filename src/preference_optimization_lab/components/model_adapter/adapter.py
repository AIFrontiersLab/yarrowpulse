"""Port and registry adapter for Model Adapter.

Interface from the architecture specification: ``process(ctx) -> None``
"""

from __future__ import annotations

from typing import Protocol

from preference_optimization_lab.components.model_adapter.config import CONFIG
from preference_optimization_lab.components.model_adapter.service import ModelAdapterService
from preference_optimization_lab.domain.models import PipelineContext

ROLE = CONFIG.role


class ModelAdapterPort(Protocol):
    """Contract the orchestrator relies on."""

    name: str
    role: str

    def process(self, ctx: PipelineContext) -> None: ...

    def describe(self) -> dict: ...


def build(services) -> ModelAdapterService:
    return ModelAdapterService(services)
