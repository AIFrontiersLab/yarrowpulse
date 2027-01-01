"""Pre- and post-conditions for User Feedback Collector.

Violations are defects, not transient faults, so they are raised as
non-retryable errors and surface as a degraded (or failed, if critical) stage.
"""

from __future__ import annotations

from preference_optimization_lab.components.user_feedback_collector.config import UserFeedbackCollectorConfig
from preference_optimization_lab.components.user_feedback_collector.errors import UserFeedbackCollectorContractViolation
from preference_optimization_lab.components.user_feedback_collector.models import UserFeedbackCollectorInput


def validate_input(ctx, config: UserFeedbackCollectorConfig) -> None:
    if len(ctx.candidates) > config.max_input_candidates:
        raise UserFeedbackCollectorContractViolation(
            "too many candidates for user_feedback_collector",
            details={"limit": config.max_input_candidates, "received": len(ctx.candidates)},
        )


def validate_output(ctx, before: UserFeedbackCollectorInput, config: UserFeedbackCollectorConfig) -> None:
    ids = [c.doc_id for c in ctx.candidates]
    if len(ids) != len(set(ids)):
        raise UserFeedbackCollectorContractViolation("duplicate candidate ids after user_feedback_collector")
    if not config.may_introduce_ids:
        unexpected = set(ids) - set(before.candidate_ids)
        if unexpected:
            raise UserFeedbackCollectorContractViolation(
                "user_feedback_collector introduced unknown candidates", details={"ids": sorted(unexpected)}
            )
    if config.enforce_sorted_output and not ctx.cache_hit:
        scores = [c.score for c in ctx.candidates]
        if scores != sorted(scores, reverse=True):
            raise UserFeedbackCollectorContractViolation("user_feedback_collector produced an unsorted ranking")
