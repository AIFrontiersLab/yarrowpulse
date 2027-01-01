"""Pre- and post-conditions for Dispatcher.

Violations are defects, not transient faults, so they are raised as
non-retryable errors and surface as a degraded (or failed, if critical) stage.
"""

from __future__ import annotations

from preference_optimization_lab.components.dispatcher.config import DispatcherConfig
from preference_optimization_lab.components.dispatcher.errors import DispatcherContractViolation
from preference_optimization_lab.components.dispatcher.models import DispatcherInput


def validate_input(ctx, config: DispatcherConfig) -> None:
    if len(ctx.candidates) > config.max_input_candidates:
        raise DispatcherContractViolation(
            "too many candidates for dispatcher",
            details={"limit": config.max_input_candidates, "received": len(ctx.candidates)},
        )


def validate_output(ctx, before: DispatcherInput, config: DispatcherConfig) -> None:
    ids = [c.doc_id for c in ctx.candidates]
    if len(ids) != len(set(ids)):
        raise DispatcherContractViolation("duplicate candidate ids after dispatcher")
    if not config.may_introduce_ids:
        unexpected = set(ids) - set(before.candidate_ids)
        if unexpected:
            raise DispatcherContractViolation(
                "dispatcher introduced unknown candidates", details={"ids": sorted(unexpected)}
            )
    if config.enforce_sorted_output and not ctx.cache_hit:
        scores = [c.score for c in ctx.candidates]
        if scores != sorted(scores, reverse=True):
            raise DispatcherContractViolation("dispatcher produced an unsorted ranking")
