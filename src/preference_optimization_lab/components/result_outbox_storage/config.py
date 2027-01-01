"""Static configuration for the Result/Outbox Storage component."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ResultOutboxStorageConfig:
    name: str = "result_outbox_storage"
    display_name: str = 'Result/Outbox Storage'
    role: str = "enrich"
    interface: str = 'process(ctx) -> None'
    responsibility: str = 'Stores adaptation results and prepares them for dispatch.'
    max_input_candidates: int = 10_000
    may_introduce_ids: bool = False
    enforce_sorted_output: bool = False


CONFIG = ResultOutboxStorageConfig()
