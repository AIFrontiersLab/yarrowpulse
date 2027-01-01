"""Port and registry adapter for Preference Processor.

Interface from the architecture specification: ``process(ctx) -> None``
"""

from __future__ import annotations

from typing import Protocol

from preference_optimization_lab.components.preference_processor.config import CONFIG
from preference_optimization_lab.components.preference_processor.service import PreferenceProcessorService
from preference_optimization_lab.domain.models import PipelineContext

ROLE = CONFIG.role


class PreferenceProcessorPort(Protocol):
    """Contract the orchestrator relies on."""

    name: str
    role: str

    def process(self, ctx: PipelineContext) -> None: ...

    def describe(self) -> dict: ...


def build(services) -> PreferenceProcessorService:
    return PreferenceProcessorService(services)
