"""Pre- and post-conditions for Preference Processor.

Violations are defects, not transient faults, so they are raised as
non-retryable errors and surface as a degraded (or failed, if critical) stage.
"""

from __future__ import annotations

from preference_optimization_lab.components.preference_processor.config import PreferenceProcessorConfig
from preference_optimization_lab.components.preference_processor.errors import PreferenceProcessorContractViolation
from preference_optimization_lab.components.preference_processor.models import PreferenceProcessorInput


def validate_input(ctx, config: PreferenceProcessorConfig) -> None:
    if len(ctx.candidates) > config.max_input_candidates:
        raise PreferenceProcessorContractViolation(
            "too many candidates for preference_processor",
            details={"limit": config.max_input_candidates, "received": len(ctx.candidates)},
        )


def validate_output(ctx, before: PreferenceProcessorInput, config: PreferenceProcessorConfig) -> None:
    ids = [c.doc_id for c in ctx.candidates]
    if len(ids) != len(set(ids)):
        raise PreferenceProcessorContractViolation("duplicate candidate ids after preference_processor")
    if not config.may_introduce_ids:
        unexpected = set(ids) - set(before.candidate_ids)
        if unexpected:
            raise PreferenceProcessorContractViolation(
                "preference_processor introduced unknown candidates", details={"ids": sorted(unexpected)}
            )
    if config.enforce_sorted_output and not ctx.cache_hit:
        scores = [c.score for c in ctx.candidates]
        if scores != sorted(scores, reverse=True):
            raise PreferenceProcessorContractViolation("preference_processor produced an unsorted ranking")
