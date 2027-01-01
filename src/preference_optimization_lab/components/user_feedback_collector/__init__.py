"""User Feedback Collector.

Gathers real-time user feedback and preferences.
"""

from preference_optimization_lab.components.user_feedback_collector.adapter import ROLE, build
from preference_optimization_lab.components.user_feedback_collector.config import CONFIG, UserFeedbackCollectorConfig
from preference_optimization_lab.components.user_feedback_collector.errors import UserFeedbackCollectorError
from preference_optimization_lab.components.user_feedback_collector.service import UserFeedbackCollectorService

__all__ = ["CONFIG", "ROLE", "build", "UserFeedbackCollectorConfig", "UserFeedbackCollectorError", "UserFeedbackCollectorService"]
