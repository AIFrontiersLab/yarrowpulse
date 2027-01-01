"""Concept-specific components. Each one specialises a stage role with its own
configuration, validation, metrics, and errors."""

from preference_optimization_lab.components.dispatcher import adapter as _dispatcher
from preference_optimization_lab.components.model_adapter import adapter as _model_adapter
from preference_optimization_lab.components.preference_processor import adapter as _preference_processor
from preference_optimization_lab.components.ranking_cache import adapter as _ranking_cache
from preference_optimization_lab.components.result_outbox_storage import adapter as _result_outbox_storage
from preference_optimization_lab.components.user_feedback_collector import adapter as _user_feedback_collector

COMPONENT_FACTORIES = {
    "user_feedback_collector": (_user_feedback_collector.ROLE, _user_feedback_collector.build),
    "preference_processor": (_preference_processor.ROLE, _preference_processor.build),
    "model_adapter": (_model_adapter.ROLE, _model_adapter.build),
    "result_outbox_storage": (_result_outbox_storage.ROLE, _result_outbox_storage.build),
    "dispatcher": (_dispatcher.ROLE, _dispatcher.build),
    "ranking_cache": (_ranking_cache.ROLE, _ranking_cache.build),
}
