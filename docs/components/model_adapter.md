# Model Adapter

Adjusts model parameters based on preference scores.

| Property | Value |
|---|---|
| Stage | `model_adapter` |
| Role | `score` |
| Interface | `process(ctx) -> None` |
| Critical | no |
| Source | `src/preference_optimization_lab/components/model_adapter/` |
| Tests | `tests/unit/components/test_component_model_adapter.py` |

## Behaviour

Blends upstream prior scores with query-aware relevance and reorders candidates.

## Contract

- Input is bounded by `max_input_candidates`.
- Output contains no duplicate ids.
- Never introduces candidate ids that were not in its input.
- Output is sorted by descending score.

## On failure

Run degrades; fallback restores upstream prior order.

## Metrics

- `component_model_adapter_runs_total`
- `component_model_adapter_candidates_out` (histogram)
- `component_model_adapter_removed_total`
