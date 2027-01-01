"""Errors raised by Dispatcher. They are ``StageError`` subclasses so the
orchestrator applies its standard retry, breaker, and fallback semantics."""

from __future__ import annotations

from preference_optimization_lab.kernel.errors import StageError


class DispatcherError(StageError):
    code = "dispatcher_error"

    def __init__(self, message: str, *, retryable: bool = False, details: dict | None = None) -> None:
        super().__init__("dispatcher", message, retryable=retryable, details=details)


class DispatcherContractViolation(DispatcherError):
    code = "dispatcher_contract_violation"
