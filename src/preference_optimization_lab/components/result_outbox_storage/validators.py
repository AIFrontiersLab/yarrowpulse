"""Pre- and post-conditions for Result/Outbox Storage.

Violations are defects, not transient faults, so they are raised as
non-retryable errors and surface as a degraded (or failed, if critical) stage.
"""

from __future__ import annotations

from preference_optimization_lab.components.result_outbox_storage.config import ResultOutboxStorageConfig
from preference_optimization_lab.components.result_outbox_storage.errors import ResultOutboxStorageContractViolation
from preference_optimization_lab.components.result_outbox_storage.models import ResultOutboxStorageInput


def validate_input(ctx, config: ResultOutboxStorageConfig) -> None:
    if len(ctx.candidates) > config.max_input_candidates:
        raise ResultOutboxStorageContractViolation(
            "too many candidates for result_outbox_storage",
            details={"limit": config.max_input_candidates, "received": len(ctx.candidates)},
        )


def validate_output(ctx, before: ResultOutboxStorageInput, config: ResultOutboxStorageConfig) -> None:
    ids = [c.doc_id for c in ctx.candidates]
    if len(ids) != len(set(ids)):
        raise ResultOutboxStorageContractViolation("duplicate candidate ids after result_outbox_storage")
    if not config.may_introduce_ids:
        unexpected = set(ids) - set(before.candidate_ids)
        if unexpected:
            raise ResultOutboxStorageContractViolation(
                "result_outbox_storage introduced unknown candidates", details={"ids": sorted(unexpected)}
            )
    if config.enforce_sorted_output and not ctx.cache_hit:
        scores = [c.score for c in ctx.candidates]
        if scores != sorted(scores, reverse=True):
            raise ResultOutboxStorageContractViolation("result_outbox_storage produced an unsorted ranking")
