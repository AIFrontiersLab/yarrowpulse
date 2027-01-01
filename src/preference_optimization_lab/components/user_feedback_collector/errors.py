"""Errors raised by User Feedback Collector. They are ``StageError`` subclasses so the
orchestrator applies its standard retry, breaker, and fallback semantics."""

from __future__ import annotations

from preference_optimization_lab.kernel.errors import StageError


class UserFeedbackCollectorError(StageError):
    code = "user_feedback_collector_error"

    def __init__(self, message: str, *, retryable: bool = False, details: dict | None = None) -> None:
        super().__init__("user_feedback_collector", message, retryable=retryable, details=details)


class UserFeedbackCollectorContractViolation(UserFeedbackCollectorError):
    code = "user_feedback_collector_contract_violation"
