"""Composition root: the only module that knows every concrete adapter.

``build_container`` turns ``Settings`` into a fully wired object graph. Tests and
embedders pass their own clock, corpus, or scorer to swap behaviour without
monkeypatching.
"""

from __future__ import annotations

from dataclasses import dataclass

from preference_optimization_lab.adapters.outbound.audit_sink import InMemoryAuditSink
from preference_optimization_lab.adapters.outbound.event_bus import InMemoryEventBus
from preference_optimization_lab.adapters.outbound.jsonl_repository import JsonlRunRepository
from preference_optimization_lab.adapters.outbound.lexical_scorer import LexicalScorer
from preference_optimization_lab.adapters.outbound.memory_corpus import InMemoryCorpus
from preference_optimization_lab.adapters.outbound.memory_repository import InMemoryRunRepository
from preference_optimization_lab.adapters.outbound.ttl_cache import TTLRankingCache
from preference_optimization_lab.application.bus import MessageBus
from preference_optimization_lab.application.commands import ApproveRun, RunPipeline
from preference_optimization_lab.application.handlers import (
    ApproveRunHandler,
    DescribePipelineHandler,
    GetRunHandler,
    ListRunsHandler,
    RunPipelineHandler,
)
from preference_optimization_lab.application.orchestrator import Orchestrator
from preference_optimization_lab.application.queries import DescribePipeline, GetRun, ListRuns
from preference_optimization_lab.application.unit_of_work import UnitOfWork
from preference_optimization_lab.config.settings import Settings
from preference_optimization_lab.governance.approvals import ApprovalService
from preference_optimization_lab.governance.budgets import BudgetGuard
from preference_optimization_lab.governance.policy_engine import PolicyEngine
from preference_optimization_lab.governance.redaction import Redactor
from preference_optimization_lab.kernel.clock import Clock, SystemClock
from preference_optimization_lab.observability.health import HealthRegistry
from preference_optimization_lab.observability.logging import configure as configure_logging
from preference_optimization_lab.observability.metrics import MetricsRegistry
from preference_optimization_lab.observability.tracing import Tracer
from preference_optimization_lab.plugins.hooks import HookManager
from preference_optimization_lab.plugins.registry import StageRegistry
from preference_optimization_lab.resilience.bulkhead import Bulkhead
from preference_optimization_lab.resilience.circuit_breaker import BreakerState, CircuitBreaker
from preference_optimization_lab.resilience.rate_limiter import KeyedRateLimiter
from preference_optimization_lab.resilience.retry import RetryPolicy
from preference_optimization_lab.stage_catalog import register_all
from preference_optimization_lab.stages.base import StageServices
from preference_optimization_lab.workflows.checkpoint import CheckpointStore


@dataclass
class Container:
    settings: Settings
    clock: Clock
    services: StageServices
    registry: StageRegistry
    stages: list
    orchestrator: Orchestrator
    runs: object
    bus: MessageBus
    health: HealthRegistry
    metrics: MetricsRegistry
    tracer: Tracer
    event_bus: InMemoryEventBus
    hooks: HookManager
    breakers: dict
    rate_limiter: KeyedRateLimiter
    checkpoints: CheckpointStore


def build_container(
    settings: Settings | None = None,
    *,
    clock: Clock | None = None,
    corpus=None,
    scorer=None,
    registry: StageRegistry | None = None,
) -> Container:
    settings = settings or Settings()
    clock = clock or SystemClock()
    configure_logging(settings.app.log_level)

    metrics = MetricsRegistry()
    tracer = Tracer(clock)
    event_bus = InMemoryEventBus()
    hooks = HookManager()
    checkpoints = CheckpointStore()
    cache = TTLRankingCache(settings.cache.capacity, settings.cache.ttl_seconds, clock=clock) if settings.cache.enabled else None

    gov = settings.governance
    services = StageServices(
        settings=settings,
        clock=clock,
        scorer=scorer or LexicalScorer(),
        corpus=corpus if corpus is not None else InMemoryCorpus(),
        cache=cache,
        audit=InMemoryAuditSink(),
        metrics=metrics,
        policy_engine=PolicyEngine(gov.role_clearances, gov.default_clearance),
        redactor=Redactor(),
        approvals=ApprovalService(),
        budget_guard=BudgetGuard(settings.budget.default_tokens, settings.budget.hard_limit_tokens),
    )

    if registry is None:
        registry = StageRegistry()
        register_all(registry)
    stages = registry.build(settings.pipeline.stages, services)

    res = settings.resilience
    breakers = {
        s.name: CircuitBreaker(s.name, failure_threshold=res.breaker_failure_threshold, reset_seconds=res.breaker_reset_seconds, clock=clock)
        for s in stages
    }
    orchestrator = Orchestrator(
        stages,
        clock=clock,
        tracer=tracer,
        metrics=metrics,
        event_bus=event_bus,
        hooks=hooks,
        checkpoints=checkpoints,
        cache=cache,
        breakers=breakers,
        retry=RetryPolicy(attempts=res.retry_attempts, base_delay=res.retry_base_delay, clock=clock),
        bulkhead=Bulkhead("pipeline", res.bulkhead_limit),
        stage_timeout_ms=settings.pipeline.stage_timeout_ms,
    )

    runs = JsonlRunRepository(settings.storage.path) if settings.storage.backend == "jsonl" else InMemoryRunRepository()
    run_handler = RunPipelineHandler(orchestrator, UnitOfWork(runs), checkpoints, clock)
    bus = MessageBus()
    bus.register(RunPipeline, run_handler)
    bus.register(ApproveRun, ApproveRunHandler(services.approvals, UnitOfWork(runs), run_handler))
    bus.register(GetRun, GetRunHandler(runs))
    bus.register(ListRuns, ListRunsHandler(runs))
    bus.register(DescribePipeline, DescribePipelineHandler(stages, registry))

    health = HealthRegistry()
    health.register("stages_loaded", lambda: len(stages) > 0)
    health.register("breakers_closed", lambda: all(b.state is not BreakerState.OPEN for b in breakers.values()))
    health.register("hooks_healthy", lambda: len(hooks.failures) == 0)

    return Container(
        settings=settings,
        clock=clock,
        services=services,
        registry=registry,
        stages=stages,
        orchestrator=orchestrator,
        runs=runs,
        bus=bus,
        health=health,
        metrics=metrics,
        tracer=tracer,
        event_bus=event_bus,
        hooks=hooks,
        breakers=breakers,
        rate_limiter=KeyedRateLimiter(res.rate_limit_per_second, res.rate_limit_burst, clock=clock),
        checkpoints=checkpoints,
    )
