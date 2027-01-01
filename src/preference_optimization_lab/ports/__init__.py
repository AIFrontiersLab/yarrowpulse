"""Ports: the interfaces the application core requires from the outside world.

Adapters under ``preference_optimization_lab.adapters`` implement these protocols. The core never
imports an adapter directly; the composition root (``container.py``) wires them.
"""

from preference_optimization_lab.ports.audit import AuditSink
from preference_optimization_lab.ports.cache import RankingCache
from preference_optimization_lab.ports.corpus import CorpusRepository
from preference_optimization_lab.ports.event_bus import EventBus
from preference_optimization_lab.ports.repository import RunRepository
from preference_optimization_lab.ports.scorer import RelevanceScorer

__all__ = ["AuditSink", "CorpusRepository", "EventBus", "RankingCache", "RelevanceScorer", "RunRepository"]
