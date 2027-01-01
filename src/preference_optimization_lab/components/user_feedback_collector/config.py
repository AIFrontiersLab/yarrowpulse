"""Static configuration for the User Feedback Collector component."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class UserFeedbackCollectorConfig:
    name: str = "user_feedback_collector"
    display_name: str = 'User Feedback Collector'
    role: str = "enrich"
    interface: str = 'process(ctx) -> None'
    responsibility: str = 'Gathers real-time user feedback and preferences.'
    max_input_candidates: int = 10_000
    may_introduce_ids: bool = False
    enforce_sorted_output: bool = False


CONFIG = UserFeedbackCollectorConfig()
