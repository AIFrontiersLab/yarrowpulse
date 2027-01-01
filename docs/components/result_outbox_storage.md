# Result/Outbox Storage

Stores adaptation results and prepares them for dispatch.

| Property | Value |
|---|---|
| Stage | `result_outbox_storage` |
| Role | `enrich` |
| Interface | `process(ctx) -> None` |
| Critical | no |
| Source | `src/preference_optimization_lab/components/result_outbox_storage/` |
| Tests | `tests/unit/components/test_component_result_outbox_storage.py` |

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

- `component_result_outbox_storage_runs_total`
- `component_result_outbox_storage_candidates_out` (histogram)
- `component_result_outbox_storage_removed_total`
