"""Model Adapter.

Adjusts model parameters based on preference scores.
"""

from preference_optimization_lab.components.model_adapter.adapter import ROLE, build
from preference_optimization_lab.components.model_adapter.config import CONFIG, ModelAdapterConfig
from preference_optimization_lab.components.model_adapter.errors import ModelAdapterError
from preference_optimization_lab.components.model_adapter.service import ModelAdapterService

__all__ = ["CONFIG", "ROLE", "build", "ModelAdapterConfig", "ModelAdapterError", "ModelAdapterService"]
