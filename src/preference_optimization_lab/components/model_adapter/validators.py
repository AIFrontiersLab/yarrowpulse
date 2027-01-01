"""Pre- and post-conditions for Model Adapter.

Violations are defects, not transient faults, so they are raised as
non-retryable errors and surface as a degraded (or failed, if critical) stage.
"""

from __future__ import annotations

from preference_optimization_lab.components.model_adapter.config import ModelAdapterConfig
from preference_optimization_lab.components.model_adapter.errors import ModelAdapterContractViolation
from preference_optimization_lab.components.model_adapter.models import ModelAdapterInput


def validate_input(ctx, config: ModelAdapterConfig) -> None:
    if len(ctx.candidates) > config.max_input_candidates:
        raise ModelAdapterContractViolation(
            "too many candidates for model_adapter",
            details={"limit": config.max_input_candidates, "received": len(ctx.candidates)},
        )


def validate_output(ctx, before: ModelAdapterInput, config: ModelAdapterConfig) -> None:
    ids = [c.doc_id for c in ctx.candidates]
    if len(ids) != len(set(ids)):
        raise ModelAdapterContractViolation("duplicate candidate ids after model_adapter")
    if not config.may_introduce_ids:
        unexpected = set(ids) - set(before.candidate_ids)
        if unexpected:
            raise ModelAdapterContractViolation(
                "model_adapter introduced unknown candidates", details={"ids": sorted(unexpected)}
            )
    if config.enforce_sorted_output and not ctx.cache_hit:
        scores = [c.score for c in ctx.candidates]
        if scores != sorted(scores, reverse=True):
            raise ModelAdapterContractViolation("model_adapter produced an unsorted ranking")
