"""Extension points: stage factories and lifecycle hooks."""

from preference_optimization_lab.plugins.hooks import HookManager
from preference_optimization_lab.plugins.registry import StageRegistry

__all__ = ["HookManager", "StageRegistry"]
