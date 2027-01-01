# Preference Optimization Lab

Building a Multi-Layer Preference Optimization Lab: A Comparative Study of Supervised and Preference-Based Adaptation

[![CI](https://img.shields.io/badge/ci-pytest-blue)](.github/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Dependencies](https://img.shields.io/badge/runtime%20deps-zero-brightgreen)
![Architecture](https://img.shields.io/badge/architecture-hexagonal-purple)

This local reference models **Preference Optimization Lab**. The proposed architecture uses **Hexagonal pipeline with pluggable stages**. The concept path centres on **User Feedback Collector**, **Preference Processor**, **Model Adapter**, **Result/Outbox Storage**, and **Dispatcher**. In this design, scoring and ordering stay behind swappable ports, answers are assembled only from surviving evidence, and candidates can be annotated without coupling to infrastructure. The runtime uses the Python standard library. Run the local tests to see which behaviors the reference exercises.

## Contents

- [Why this exists](#why-this-exists)
- [Architecture at a glance](#architecture-at-a-glance)
- [Pipeline stages](#pipeline-stages)
- [Components](#components)
- [Quick start](#quick-start)
- [HTTP API](#http-api)
- [Configuration](#configuration)
- [Governance model](#governance-model)
- [Resilience model](#resilience-model)
- [Observability](#observability)
- [Design trade-offs](#design-trade-offs)
- [Failure modes](#failure-modes)
- [Project layout](#project-layout)
- [Testing strategy](#testing-strategy)
- [Extending the pipeline](#extending-the-pipeline)
- [Deployment](#deployment)
- [Design integrity](#design-integrity)
- [Limitations](#limitations)

## Why this exists

Compare supervised and preference-based adaptation.

Preference-based adaptation offers a promising path for capturing nuanced user preferences in real-time, but it requires careful architectural design to ensure system reliability and scalability.

Most write-ups of Hexagonal pipeline with pluggable stages stop at a box diagram. This repository goes further: every box is a module, every arrow is a port, and every failure mode named in the design has a test that injects it.

## Architecture at a glance

**Preference Optimization Lab** follows **Hexagonal pipeline with pluggable stages**.

Concept components and how they collaborate:

- **User Feedback Collector** (`enrich`): Gathers real-time user feedback and preferences.

- **Preference Processor** (`answer`): Processes feedback to generate preference scores.

- **Model Adapter** (`score`): Adjusts model parameters based on preference scores.

- **Result/Outbox Storage** (`enrich`): Stores adaptation results and prepares them for dispatch.

- **Dispatcher** (`enrich`): Ensures at-least-once delivery of adaptation results.

The service is hexagonal: inbound adapters (HTTP, CLI) drive an application bus; domain rules and stage strategies sit inside; outbound adapters implement ports for persistence, corpus access, caching, events, and audit. Only `container.py` wires concrete classes.

```mermaid
flowchart TB
    subgraph Inbound[Inbound adapters]
        http[WSGI HTTP API]
        cli[CLI]
    end
    subgraph Application
        bus[Message bus] --> handlers[Use-case handlers]
        handlers --> orch[Orchestrator]
        handlers --> uow[Unit of work]
    end
    subgraph Core[Domain + stages]
        stages[Stage strategies] --> domain[Domain model and rules]
        components[Concept components] --> stages
    end
    subgraph CrossCutting[Cross-cutting]
        res[Resilience]
        gov[Governance]
        obs[Observability]
        wf[Workflows]
    end
    subgraph Outbound[Outbound adapters]
        repo[Run repositories]
        corpus[Corpus]
        cache[TTL cache]
        events[Event bus]
        audit[Audit sinks]
    end
    http --> bus
    cli --> bus
    orch --> stages
    orch --> res
    orch --> obs
    orch --> wf
    stages --> gov
    stages -. ports .-> Outbound
    uow -. ports .-> repo
```

### Request flow

```mermaid
flowchart LR
    client([Client]) --> api[HTTP / CLI adapter]
    api --> bus[[Message bus]]
    bus --> orch{{Orchestrator}}
    orch --> s0["Intake<br/><i>ingest</i>"]
    s0 --> s1["Corpus Retrieval<br/><i>retrieve</i>"]
    s1 --> s2["User Feedback Collector<br/><i>enrich</i>"]
    s2 --> s3["Result/Outbox Storage<br/><i>enrich</i>"]
    s3 --> s4["Dispatcher<br/><i>enrich</i>"]
    s4 --> s5["Ranking Cache<br/><i>cache</i>"]
    s5 --> s6["Model Adapter<br/><i>score</i>"]
    s6 --> s7["Graceful Fallback<br/><i>fallback</i>"]
    s7 --> s8["Access Policy<br/><i>policy</i>"]
    s8 --> s9["Preference Processor<br/><i>answer</i>"]
    s9 --> out([Outcome: answer or abstain])
    orch -.-> obs[(Metrics / traces / audit)]
    orch -.-> store[(Run repository)]
```

### Data flow

1. User Feedback Collector (enrich): Gathers real-time user feedback and preferences.
2. Preference Processor (answer): Processes feedback to generate preference scores.
3. Model Adapter (score): Adjusts model parameters based on preference scores.
4. Result/Outbox Storage (enrich): Stores adaptation results and prepares them for dispatch.
5. Dispatcher (enrich): Ensures at-least-once delivery of adaptation results.

## Pipeline stages

For **Preference Optimization Lab**, the default stage order is `intake`, `corpus_retrieval`, `user_feedback_collector`, `result_outbox_storage`, `dispatcher`, `ranking_cache`, `model_adapter`, `graceful_fallback`, `access_policy`, and `preference_processor`. Stages are ordered by role so ingest comes first, policy and budget gates sit before release, and answer assembly is last. Override the topology with `pipeline.stages` in any profile or `PREFERENCE_OPTIMIZATION_LAB_PIPELINE__STAGES`.

| # | Stage | Role | Critical | Source |
|---|---|---|---|---|
| 1 | `intake` (Intake) | `ingest` | yes | built-in |
| 2 | `corpus_retrieval` (Corpus Retrieval) | `retrieve` | no | built-in |
| 3 | `user_feedback_collector` (User Feedback Collector) | `enrich` | no | [component](docs/components/user_feedback_collector.md) |
| 4 | `result_outbox_storage` (Result/Outbox Storage) | `enrich` | no | [component](docs/components/result_outbox_storage.md) |
| 5 | `dispatcher` (Dispatcher) | `enrich` | no | [component](docs/components/dispatcher.md) |
| 6 | `ranking_cache` (Ranking Cache) | `cache` | no | [component](docs/components/ranking_cache.md) |
| 7 | `model_adapter` (Model Adapter) | `score` | no | [component](docs/components/model_adapter.md) |
| 8 | `graceful_fallback` (Graceful Fallback) | `fallback` | no | built-in |
| 9 | `access_policy` (Access Policy) | `policy` | yes | built-in |
| 10 | `preference_processor` (Preference Processor) | `answer` | yes | [component](docs/components/preference_processor.md) |

## Components

| Component | Role | Responsibility |
|---|---|---|
| [User Feedback Collector](docs/components/user_feedback_collector.md) | `enrich` | Gathers real-time user feedback and preferences. |
| [Preference Processor](docs/components/preference_processor.md) | `answer` | Processes feedback to generate preference scores. |
| [Model Adapter](docs/components/model_adapter.md) | `score` | Adjusts model parameters based on preference scores. |
| [Result/Outbox Storage](docs/components/result_outbox_storage.md) | `enrich` | Stores adaptation results and prepares them for dispatch. |
| [Dispatcher](docs/components/dispatcher.md) | `enrich` | Ensures at-least-once delivery of adaptation results. |
| [Ranking Cache](docs/components/ranking_cache.md) | `cache` | Short-circuits repeated identical requests with a TTL-bounded ranking cache keyed by principal. |

Concept modules for **Preference Optimization Lab** live under `src/preference_optimization_lab/components/` (`user_feedback_collector/`, `preference_processor/`, `model_adapter/`, `result_outbox_storage/`, and `dispatcher/`). Each folder owns its config, port, service, validators, models, metrics, errors, and registry adapter.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
make test
python -m preference_optimization_lab describe
python -m preference_optimization_lab run examples/requests/governed_query.json
python -m preference_optimization_lab serve --port 8080
```

Library use for **Preference Optimization Lab**:

```python
from preference_optimization_lab import build_container
from preference_optimization_lab.application.commands import RunPipeline

container = build_container()
outcome = container.bus.handle(RunPipeline(request={
    "query": 'How does Preference Optimization Lab address: Compare supervised and preference-based adaptation?',
    "principal": {"subject": "alice", "roles": ["reader"], "groups": ["eng"]},
    "candidates": [{"doc_id": "a", "text": 'Compare supervised and preference-based adaptation.', "score": 0.8}],
}))
print(outcome["status"], outcome.get("answer"))
```

## HTTP API

| Method | Path | Purpose |
|---|---|---|
| GET | `/healthz` | Liveness for **Preference Optimization Lab** |
| GET | `/readyz` | Readiness (stages loaded, breakers closed, hooks healthy) |
| GET | `/metrics` | Prometheus exposition for this service |
| GET | `/v1/pipeline` | Stage topology for `preference_optimization_lab` |
| POST | `/v1/runs` | Execute a run of this pipeline |
| GET | `/v1/runs` | Recent run summaries |
| GET | `/v1/runs/{run_id}` | Full run record including checkpoints |

A run returns HTTP `200` when completed or abstained. Errors share one envelope: `{"error": {"code", "message", "details"}, "request_id"}`. Full reference: [docs/api/http.md](docs/api/http.md) and [docs/api/openapi.yaml](docs/api/openapi.yaml).

## Configuration

Configuration for **Preference Optimization Lab** follows precedence: code defaults < TOML profile (`--config` or `PREFERENCE_OPTIMIZATION_LAB_CONFIG`) < environment (`PREFERENCE_OPTIMIZATION_LAB_<SECTION>__<KEY>`). Unknown keys are rejected at startup.

Knobs that matter most for this design: `PREFERENCE_OPTIMIZATION_LAB_PIPELINE__TOP_K`, `PREFERENCE_OPTIMIZATION_LAB_CACHE__ENABLED`, and `PREFERENCE_OPTIMIZATION_LAB_GOVERNANCE__REDACT_PII`.

```bash
PREFERENCE_OPTIMIZATION_LAB_PIPELINE__TOP_K=5 PREFERENCE_OPTIMIZATION_LAB_CACHE__ENABLED=false python -m preference_optimization_lab config
```

Profiles: [`config/default.toml`](config/default.toml), `development.toml`, `production.toml`, `test.toml`. Reference: [docs/api/configuration.md](docs/api/configuration.md).

## Governance model

Governance for **Preference Optimization Lab** is enforced by the stages in this pipeline (`policy`).

- **Operation authorization:** callers need `run:create` before they can drive **Preference Optimization Lab**.
- **Fail-closed access policy:** tenant, clearance, and ACL checks deny by default; if the policy stage fails, no candidate survives.
- **PII redaction:** e-mail, phone, SSN, and card numbers are redacted before text reaches answer assembly in **Preference Optimization Lab**.
- **Evidence-backed release:** answer assembly abstains when surviving evidence is insufficient for **Preference Optimization Lab**.

Details: [docs/architecture/governance.md](docs/architecture/governance.md), [docs/architecture/security.md](docs/architecture/security.md).

## Resilience model

**Preference Optimization Lab** treats `intake`, `access_policy`, and `preference_processor` as critical (failure stops or fails closed). Non-critical stages such as `corpus_retrieval`, `user_feedback_collector`, `result_outbox_storage`, `dispatcher`, and `ranking_cache` degrade and continue when possible.

| Mechanism | Scope | Behaviour for this service |
|---|---|---|
| Circuit breaker | per stage | closed → open after N failures → half-open after reset |
| Retry | per stage call | exponential backoff, retryable errors only |
| Deadline | per stage | overruns are flagged in events and metrics |
| Bulkhead | per process | rejects work beyond the in-flight limit |
| Rate limiter | per tenant | token bucket on mutating HTTP calls |
| Fallback | pipeline | restores prior-score order when a non-critical stage degrades |

```mermaid
stateDiagram-v2
    [*] --> closed
    closed --> open: failures >= threshold
    open --> half_open: reset timeout elapsed
    half_open --> closed: probe succeeds
    half_open --> open: probe fails
```

Details: [docs/architecture/resilience.md](docs/architecture/resilience.md).

## Observability

Observability is first-class for **Preference Optimization Lab**:

- Structured JSON logs with run and request ids.
- In-process tracing with nested spans (`run` → `stage:<name>`).
- Prometheus metrics: `pipeline_runs_total`, `stage_executions_total`, `stage_duration_ms`, plus `component_user_feedback_collector_runs_total`, `component_preference_processor_runs_total`, `component_model_adapter_runs_total`, and `component_result_outbox_storage_runs_total`.
- Per-stage checkpoints stored with every run record.
- Domain events on an internal bus (`run.started`, `run.completed`, `run.abstained`, `run.failed`, `stage.degraded`, and `candidate.denied`).

## Design trade-offs

See [docs/trade-offs.md](docs/trade-offs.md).

The structural decisions are recorded as ADRs in [docs/adr/](docs/adr/).

## Failure modes


Per-stage behaviour in this repository:
| Stage | Role | On failure |
|---|---|---|
| `intake` (Intake) | `ingest` | Run fails; the request never reaches retrieval. |
| `corpus_retrieval` (Corpus Retrieval) | `retrieve` | Run degrades; supplied candidates (if any) continue. |
| `user_feedback_collector` (User Feedback Collector) | `enrich` | Run degrades; candidates continue without annotations. |
| `result_outbox_storage` (Result/Outbox Storage) | `enrich` | Run degrades; candidates continue without annotations. |
| `dispatcher` (Dispatcher) | `enrich` | Run degrades; candidates continue without annotations. |
| `ranking_cache` (Ranking Cache) | `cache` | Run degrades; the request is treated as a cache miss. |
| `model_adapter` (Model Adapter) | `score` | Run degrades; fallback restores upstream prior order. |
| `graceful_fallback` (Graceful Fallback) | `fallback` | Run degrades; ordering from the last healthy stage is kept. |
| `access_policy` (Access Policy) | `policy` | Run fails closed: no candidates survive, the run abstains with `policy_unavailable`. |
| `preference_processor` (Preference Processor) | `answer` | Run fails with `stage_failure:<name>`. |

These behaviours are listed in [docs/failure-modes.md](docs/failure-modes.md) and exercised in `tests/integration/test_degradation.py`.

## Project layout

```text
src/preference_optimization_lab/
├── kernel/          # Result, errors, ids, clock, specification helpers
├── config/          # typed settings, TOML + env loader
├── domain/          # entities, policies, and invariants for Preference Optimization Lab
├── ports/           # protocols the core needs
├── stages/          # role strategies used by this pipeline
├── components/      # concept components for Preference Optimization Lab
│   ├── user_feedback_collector/     # User Feedback Collector (enrich)
│   ├── preference_processor/     # Preference Processor (answer)
│   ├── model_adapter/     # Model Adapter (score)
│   ├── result_outbox_storage/     # Result/Outbox Storage (enrich)
│   ├── dispatcher/     # Dispatcher (enrich)
├── application/     # orchestrator, handlers, bus, unit of work
├── resilience/      # breaker, retry, deadline, bulkhead, rate limiter
├── governance/      # policy engine, RBAC, redaction
├── observability/   # logging, tracing, metrics, audit, health
├── workflows/       # run state machine and checkpoints
├── plugins/         # stage registry and lifecycle hooks
├── adapters/        # HTTP, CLI, and outbound adapters
├── container.py     # composition root
└── stage_catalog.py # default topology for preference-optimization-lab
tests/               # unit, integration, contract, property, e2e
docs/                # architecture, ADRs, components, runbooks, API
deploy/              # Kubernetes manifests and Helm chart
examples/            # sample requests and corpus for Preference Optimization Lab
benchmarks/          # throughput and latency harness
```

## Testing strategy

| Layer | Location | What it proves for **Preference Optimization Lab** |
|---|---|---|
| Unit | `tests/unit/` | each module in isolation with fake clocks and in-memory adapters |
| Component | `tests/unit/components/` | `test_component_user_feedback_collector.py`, `test_component_preference_processor.py`, `test_component_model_adapter.py`, and `test_component_result_outbox_storage.py` honour their contracts |
| Contract | `tests/contract/` | adapters satisfy ports; every registered stage honours the stage contract |
| Integration | `tests/integration/` | orchestrator, HTTP, CLI, degradation, and breaker behaviour |
| Property | `tests/property/` | seeded randomized requests never violate ordering or access invariants |
| Scenario | `tests/e2e/` | data-driven scenarios in `tests/fixtures/scenarios.json` |

```bash
make test
make test-fast
make bench
```

## Extending the pipeline

Register a new stage for **Preference Optimization Lab** without touching the orchestrator:

```python
from preference_optimization_lab.plugins.registry import StageRegistry
from preference_optimization_lab.stage_catalog import register_all
from preference_optimization_lab.stages.base import Stage

class PreferenceSignal(Stage):
    role = 'score'
    def process(self, ctx):
        # project-specific enrichment for Preference Optimization Lab
        for c in ctx.candidates:
            c.score += 0.01
        ctx.candidates.sort(key=lambda c: -c.score)

registry = StageRegistry()
register_all(registry)
registry.register('preference_signal', 'score', lambda s: PreferenceSignal('preference_signal', s), source="plugin")
```

Then add `'preference_signal'` to `pipeline.stages`. See
[docs/guides/extending-stages.md](docs/guides/extending-stages.md) and
[examples/custom_stage_plugin.py](examples/custom_stage_plugin.py).

## Deployment

- Container image: [`Dockerfile`](Dockerfile) (non-root, health-checked) for `preference_optimization_lab`.
- Local stack: [`docker-compose.yml`](docker-compose.yml).
- Kubernetes: [`deploy/k8s/`](deploy/k8s/) (Deployment, Service, HPA, PDB, NetworkPolicy, ConfigMap).
- Helm: [`deploy/helm/preference-optimization-lab/`](deploy/helm/preference-optimization-lab/).

```mermaid
flowchart LR
    lb[Ingress / load balancer] --> svc[Service]
    svc --> p1[preference-optimization-lab pod 1]
    svc --> p2[preference-optimization-lab pod 2]
    svc --> p3[preference-optimization-lab pod N]
    hpa[HorizontalPodAutoscaler] -. scales .-> p1
    cm[(ConfigMap: TOML profile)] -.-> p1
    prom[(Prometheus)] -. scrapes /metrics .-> svc
    pvc[(Volume: jsonl runs + audit)] -.-> p1
```

## Design integrity

Design decisions for **Preference Optimization Lab** are recorded as ADRs under [docs/adr/](docs/adr/). The executable test suite in this repository is the authoritative check of runtime behaviour.

## Limitations

- The reference scorer is lexical (BM25-style). Production deployments should register a learned relevance model behind the same `RelevanceScorer` port.
- Persistence is in-memory or JSON Lines. Use a transactional store behind `RunRepository` for multi-replica deployments of **Preference Optimization Lab**.
- The event bus and tracer are in-process. Bridge them to your platform's messaging and tracing systems via the provided ports.

## License

MIT. See [LICENSE](LICENSE).

## Durable execution

Run `python -m pytest tests/test_durable.py -v` with src on PYTHONPATH.
The preference_optimization_lab.durable module reserves a SQLite writer, checks a tenant-scoped
request key, executes the worker and commits its result as a pending event.
The dispatcher retries unacknowledged events. Consumers must deduplicate by tenant
and key. Use a trusted tenant identifier and a local file. This reference holds
a writer lock during computation and stores inputs in plaintext.
