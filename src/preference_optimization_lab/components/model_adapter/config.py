"""Static configuration for the Model Adapter component."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ModelAdapterConfig:
    name: str = "model_adapter"
    display_name: str = 'Model Adapter'
    role: str = "score"
    interface: str = 'process(ctx) -> None'
    responsibility: str = 'Adjusts model parameters based on preference scores.'
    max_input_candidates: int = 10_000
    may_introduce_ids: bool = False
    enforce_sorted_output: bool = True


CONFIG = ModelAdapterConfig()
