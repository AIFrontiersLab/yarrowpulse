# Components (C4 level 3)

| # | Stage | Role | Critical | Source |
|---|---|---|---|---|
| 1 | `intake` (Intake) | `ingest` | yes | built-in |
| 2 | `corpus_retrieval` (Corpus Retrieval) | `retrieve` | no | built-in |
| 3 | `user_feedback_collector` (User Feedback Collector) | `enrich` | no | [component](../components/user_feedback_collector.md) |
| 4 | `result_outbox_storage` (Result/Outbox Storage) | `enrich` | no | [component](../components/result_outbox_storage.md) |
| 5 | `dispatcher` (Dispatcher) | `enrich` | no | [component](../components/dispatcher.md) |
| 6 | `ranking_cache` (Ranking Cache) | `cache` | no | [component](../components/ranking_cache.md) |
| 7 | `model_adapter` (Model Adapter) | `score` | no | [component](../components/model_adapter.md) |
| 8 | `graceful_fallback` (Graceful Fallback) | `fallback` | no | built-in |
| 9 | `access_policy` (Access Policy) | `policy` | yes | built-in |
| 10 | `preference_processor` (Preference Processor) | `answer` | yes | [component](../components/preference_processor.md) |

Each concept component follows the same internal layout so reviewers can navigate
any of them blind: `config.py`, `port.py`, `service.py`, `validators.py`, `models.py`,
`metrics.py`, `errors.py`, `adapter.py`.
