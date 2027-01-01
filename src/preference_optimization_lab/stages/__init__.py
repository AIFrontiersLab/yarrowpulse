"""Role implementations. Components specialise one of these strategies."""

from preference_optimization_lab.stages.answer import AnswerStage
from preference_optimization_lab.stages.approval import ApprovalStage
from preference_optimization_lab.stages.audit import AuditStage
from preference_optimization_lab.stages.base import Stage, StageServices
from preference_optimization_lab.stages.budget import BudgetStage
from preference_optimization_lab.stages.cache import CacheStage
from preference_optimization_lab.stages.enrich import EnrichStage
from preference_optimization_lab.stages.fallback import FallbackStage
from preference_optimization_lab.stages.ingest import IngestStage
from preference_optimization_lab.stages.policy import PolicyStage
from preference_optimization_lab.stages.retrieve import RetrieveStage
from preference_optimization_lab.stages.score import ScoreStage

ROLE_CLASSES: dict[str, type[Stage]] = {
    "ingest": IngestStage,
    "retrieve": RetrieveStage,
    "enrich": EnrichStage,
    "score": ScoreStage,
    "cache": CacheStage,
    "policy": PolicyStage,
    "budget": BudgetStage,
    "approval": ApprovalStage,
    "fallback": FallbackStage,
    "audit": AuditStage,
    "answer": AnswerStage,
}

__all__ = ["ROLE_CLASSES", "Stage", "StageServices", *[cls.__name__ for cls in ROLE_CLASSES.values()]]
