# Dispatcher

Ensures at-least-once delivery of adaptation results.

| Property | Value |
|---|---|
| Stage | `dispatcher` |
| Role | `enrich` |
| Interface | `process(ctx) -> None` |
| Critical | no |
| Source | `src/preference_optimization_lab/components/dispatcher/` |
| Tests | `tests/unit/components/test_component_dispatcher.py` |

## Behaviour

Annotates candidates with structural features and collapses exact duplicates.

## Contract

- Input is bounded by `max_input_candidates`.
- Output contains no duplicate ids.
- Never introduces candidate ids that were not in its input.
- Ordering is preserved or intentionally changed per role.

## On failure

Run degrades; candidates continue without annotations.

## Metrics

- `component_dispatcher_runs_total`
- `component_dispatcher_candidates_out` (histogram)
- `component_dispatcher_removed_total`
