"""Dispatcher.

Ensures at-least-once delivery of adaptation results.
"""

from preference_optimization_lab.components.dispatcher.adapter import ROLE, build
from preference_optimization_lab.components.dispatcher.config import CONFIG, DispatcherConfig
from preference_optimization_lab.components.dispatcher.errors import DispatcherError
from preference_optimization_lab.components.dispatcher.service import DispatcherService

__all__ = ["CONFIG", "ROLE", "build", "DispatcherConfig", "DispatcherError", "DispatcherService"]
