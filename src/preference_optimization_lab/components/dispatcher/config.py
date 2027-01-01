"""Static configuration for the Dispatcher component."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DispatcherConfig:
    name: str = "dispatcher"
    display_name: str = 'Dispatcher'
    role: str = "enrich"
    interface: str = 'process(ctx) -> None'
    responsibility: str = 'Ensures at-least-once delivery of adaptation results.'
    max_input_candidates: int = 10_000
    may_introduce_ids: bool = False
    enforce_sorted_output: bool = False


CONFIG = DispatcherConfig()
