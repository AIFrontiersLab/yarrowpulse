"""Errors raised by Preference Processor. They are ``StageError`` subclasses so the
orchestrator applies its standard retry, breaker, and fallback semantics."""

from __future__ import annotations

from preference_optimization_lab.kernel.errors import StageError


class PreferenceProcessorError(StageError):
    code = "preference_processor_error"

    def __init__(self, message: str, *, retryable: bool = False, details: dict | None = None) -> None:
        super().__init__("preference_processor", message, retryable=retryable, details=details)


class PreferenceProcessorContractViolation(PreferenceProcessorError):
    code = "preference_processor_contract_violation"
