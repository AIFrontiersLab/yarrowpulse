"""Port and registry adapter for Dispatcher.

Interface from the architecture specification: ``process(ctx) -> None``
"""

from __future__ import annotations

from typing import Protocol

from preference_optimization_lab.components.dispatcher.config import CONFIG
from preference_optimization_lab.components.dispatcher.service import DispatcherService
from preference_optimization_lab.domain.models import PipelineContext

ROLE = CONFIG.role


class DispatcherPort(Protocol):
    """Contract the orchestrator relies on."""

    name: str
    role: str

    def process(self, ctx: PipelineContext) -> None: ...

    def describe(self) -> dict: ...


def build(services) -> DispatcherService:
    return DispatcherService(services)
