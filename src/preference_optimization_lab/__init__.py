"""Preference Optimization Lab: governed reference service.

Building a Multi-Layer Preference Optimization Lab: A Comparative Study of Supervised and Preference-Based Adaptation

Public entry points:

* ``build_container`` - wire the full object graph from settings.
* ``run`` - execute a single request and return the outcome as a dict.
"""

from preference_optimization_lab.application.pipeline import run
from preference_optimization_lab.container import build_container
from preference_optimization_lab.version import __version__

__all__ = ["__version__", "build_container", "run"]
