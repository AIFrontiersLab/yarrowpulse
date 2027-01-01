"""Stage catalog for Preference Optimization Lab.

Declares the default stage order and registers every built-in and component stage
with the plugin registry. Imports of stage classes are deferred so configuration
modules can read ``DEFAULT_STAGE_ORDER`` without import cycles.
"""

from __future__ import annotations

DEFAULT_STAGE_ORDER = [
    "intake",
    "corpus_retrieval",
    "user_feedback_collector",
    "result_outbox_storage",
    "dispatcher",
    "ranking_cache",
    "model_adapter",
    "graceful_fallback",
    "access_policy",
    "preference_processor",
]

BUILTINS = {
    "intake": "ingest",
    "corpus_retrieval": "retrieve",
    "relevance_scoring": "score",
    "access_policy": "policy",
    "graceful_fallback": "fallback",
    "answer_assembly": "answer",
}

COMPONENTS = [
    {"name": 'User Feedback Collector', "slug": "user_feedback_collector", "role": "enrich", "origin": "spec"},
    {"name": 'Preference Processor', "slug": "preference_processor", "role": "answer", "origin": "spec"},
    {"name": 'Model Adapter', "slug": "model_adapter", "role": "score", "origin": "spec"},
    {"name": 'Result/Outbox Storage', "slug": "result_outbox_storage", "role": "enrich", "origin": "spec"},
    {"name": 'Dispatcher', "slug": "dispatcher", "role": "enrich", "origin": "spec"},
    {"name": 'Ranking Cache', "slug": "ranking_cache", "role": "cache", "origin": "padded"},
]


def register_all(registry) -> None:
    from preference_optimization_lab.components import COMPONENT_FACTORIES
    from preference_optimization_lab.stages import ROLE_CLASSES

    for name, role in BUILTINS.items():
        cls = ROLE_CLASSES[role]
        registry.register(name, role, lambda services, cls=cls, name=name: cls(name, services), source="builtin")
    for name, (role, factory) in COMPONENT_FACTORIES.items():
        registry.register(name, role, factory, source="component")
