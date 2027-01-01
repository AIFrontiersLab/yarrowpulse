"""Result/Outbox Storage.

Stores adaptation results and prepares them for dispatch.
"""

from preference_optimization_lab.components.result_outbox_storage.adapter import ROLE, build
from preference_optimization_lab.components.result_outbox_storage.config import CONFIG, ResultOutboxStorageConfig
from preference_optimization_lab.components.result_outbox_storage.errors import ResultOutboxStorageError
from preference_optimization_lab.components.result_outbox_storage.service import ResultOutboxStorageService

__all__ = ["CONFIG", "ROLE", "build", "ResultOutboxStorageConfig", "ResultOutboxStorageError", "ResultOutboxStorageService"]
