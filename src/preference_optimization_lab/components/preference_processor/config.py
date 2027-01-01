"""Static configuration for the Preference Processor component."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PreferenceProcessorConfig:
    name: str = "preference_processor"
    display_name: str = 'Preference Processor'
    role: str = "answer"
    interface: str = 'process(ctx) -> None'
    responsibility: str = 'Processes feedback to generate preference scores.'
    max_input_candidates: int = 10_000
    may_introduce_ids: bool = False
    enforce_sorted_output: bool = False


CONFIG = PreferenceProcessorConfig()
