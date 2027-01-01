# Result/Outbox Storage

Stores adaptation results and prepares them for dispatch.

| Property | Value |
|---|---|
| Stage name | `result_outbox_storage` |
| Role | `enrich` |
| Interface | `process(ctx) -> None` |
| Critical | No. A failure degrades the run and downstream fallback restores a safe ordering. |
| Origin | architecture specification |

## Files

| File | Purpose |
|---|---|
| `config.py` | Frozen configuration dataclass and defaults |
| `service.py` | `ResultOutboxStorageService` (role strategy plus contract checks) and metric recording |
| `validators.py` | Pre/post conditions (bounded input, no duplicate or unknown ids, ordering) |
| `models.py` | Input snapshot and per-run report |
| `errors.py` | Component error types (all `StageError` subclasses) |
| `adapter.py` | Port protocol and the factory registered in the stage registry |

## Behaviour

Annotates candidates with structural features and collapses exact duplicates.

See also [`docs/components/result_outbox_storage.md`](../../../../docs/components/result_outbox_storage.md).
