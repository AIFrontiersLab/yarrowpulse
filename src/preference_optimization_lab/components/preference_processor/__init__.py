"""Preference Processor.

Processes feedback to generate preference scores.
"""

from preference_optimization_lab.components.preference_processor.adapter import ROLE, build
from preference_optimization_lab.components.preference_processor.config import CONFIG, PreferenceProcessorConfig
from preference_optimization_lab.components.preference_processor.errors import PreferenceProcessorError
from preference_optimization_lab.components.preference_processor.service import PreferenceProcessorService

__all__ = ["CONFIG", "ROLE", "build", "PreferenceProcessorConfig", "PreferenceProcessorError", "PreferenceProcessorService"]
