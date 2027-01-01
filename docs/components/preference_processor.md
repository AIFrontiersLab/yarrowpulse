# Preference Processor

Processes feedback to generate preference scores.

| Property | Value |
|---|---|
| Stage | `preference_processor` |
| Role | `answer` |
| Interface | `process(ctx) -> None` |
| Critical | yes |
| Source | `src/preference_optimization_lab/components/preference_processor/` |
| Tests | `tests/unit/components/test_component_preference_processor.py` |

## Behaviour

Assembles a citation-backed answer, or abstains when evidence is insufficient.

## Contract

- Input is bounded by `max_input_candidates`.
- Output contains no duplicate ids.
- Never introduces candidate ids that were not in its input.
- Ordering is preserved or intentionally changed per role.

## On failure

Run fails with `stage_failure:<name>`.

## Metrics

- `component_preference_processor_runs_total`
- `component_preference_processor_candidates_out` (histogram)
- `component_preference_processor_removed_total`
