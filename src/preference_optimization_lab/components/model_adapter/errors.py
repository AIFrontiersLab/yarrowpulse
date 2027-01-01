"""Errors raised by Model Adapter. They are ``StageError`` subclasses so the
orchestrator applies its standard retry, breaker, and fallback semantics."""

from __future__ import annotations

from preference_optimization_lab.kernel.errors import StageError


class ModelAdapterError(StageError):
    code = "model_adapter_error"

    def __init__(self, message: str, *, retryable: bool = False, details: dict | None = None) -> None:
        super().__init__("model_adapter", message, retryable=retryable, details=details)


class ModelAdapterContractViolation(ModelAdapterError):
    code = "model_adapter_contract_violation"
