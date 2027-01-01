# User Feedback Collector

Gathers real-time user feedback and preferences.

| Property | Value |
|---|---|
| Stage | `user_feedback_collector` |
| Role | `enrich` |
| Interface | `process(ctx) -> None` |
| Critical | no |
| Source | `src/preference_optimization_lab/components/user_feedback_collector/` |
| Tests | `tests/unit/components/test_component_user_feedback_collector.py` |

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

- `component_user_feedback_collector_runs_total`
- `component_user_feedback_collector_candidates_out` (histogram)
- `component_user_feedback_collector_removed_total`
