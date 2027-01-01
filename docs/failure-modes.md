# Failure modes

## From the design specification

- None listed.

## Per stage

| Stage | Role | Behaviour on failure |
|---|---|---|
| `intake` | `ingest` | Run fails; the request never reaches retrieval. |
| `corpus_retrieval` | `retrieve` | Run degrades; supplied candidates (if any) continue. |
| `user_feedback_collector` | `enrich` | Run degrades; candidates continue without annotations. |
| `result_outbox_storage` | `enrich` | Run degrades; candidates continue without annotations. |
| `dispatcher` | `enrich` | Run degrades; candidates continue without annotations. |
| `ranking_cache` | `cache` | Run degrades; the request is treated as a cache miss. |
| `model_adapter` | `score` | Run degrades; fallback restores upstream prior order. |
| `graceful_fallback` | `fallback` | Run degrades; ordering from the last healthy stage is kept. |
| `access_policy` | `policy` | Run fails closed: no candidates survive, the run abstains with `policy_unavailable`. |
| `preference_processor` | `answer` | Run fails with `stage_failure:<name>`. |

## Platform

| Condition | Behaviour |
|---|---|
| Bulkhead full | 503 `stage_error` |
| Rate limited | 429 `budget_exceeded` |
| Breaker open | stage reported `degraded` with `circuit_open`; `/readyz` fails |
| Hook raises | captured in `hooks.failures`; run continues |
| Event handler raises | captured in `dead_letters`; run continues |
