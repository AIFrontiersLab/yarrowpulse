"""Port and registry adapter for User Feedback Collector.

Interface from the architecture specification: ``process(ctx) -> None``
"""

from __future__ import annotations

from typing import Protocol

from preference_optimization_lab.components.user_feedback_collector.config import CONFIG
from preference_optimization_lab.components.user_feedback_collector.service import UserFeedbackCollectorService
from preference_optimization_lab.domain.models import PipelineContext

ROLE = CONFIG.role


class UserFeedbackCollectorPort(Protocol):
    """Contract the orchestrator relies on."""

    name: str
    role: str

    def process(self, ctx: PipelineContext) -> None: ...

    def describe(self) -> dict: ...


def build(services) -> UserFeedbackCollectorService:
    return UserFeedbackCollectorService(services)
