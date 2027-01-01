"""Errors raised by Result/Outbox Storage. They are ``StageError`` subclasses so the
orchestrator applies its standard retry, breaker, and fallback semantics."""

from __future__ import annotations

from preference_optimization_lab.kernel.errors import StageError


class ResultOutboxStorageError(StageError):
    code = "result_outbox_storage_error"

    def __init__(self, message: str, *, retryable: bool = False, details: dict | None = None) -> None:
        super().__init__("result_outbox_storage", message, retryable=retryable, details=details)


class ResultOutboxStorageContractViolation(ResultOutboxStorageError):
    code = "result_outbox_storage_contract_violation"
