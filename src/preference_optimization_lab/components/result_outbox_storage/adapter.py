"""Port and registry adapter for Result/Outbox Storage.

Interface from the architecture specification: ``process(ctx) -> None``
"""

from __future__ import annotations

from typing import Protocol

from preference_optimization_lab.components.result_outbox_storage.config import CONFIG
from preference_optimization_lab.components.result_outbox_storage.service import ResultOutboxStorageService
from preference_optimization_lab.domain.models import PipelineContext

ROLE = CONFIG.role


class ResultOutboxStoragePort(Protocol):
    """Contract the orchestrator relies on."""

    name: str
    role: str

    def process(self, ctx: PipelineContext) -> None: ...

    def describe(self) -> dict: ...


def build(services) -> ResultOutboxStorageService:
    return ResultOutboxStorageService(services)
