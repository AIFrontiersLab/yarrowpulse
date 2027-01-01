#!/usr/bin/env bash
set -euo pipefail
export PREFERENCE_OPTIMIZATION_LAB_CONFIG=${PREFERENCE_OPTIMIZATION_LAB_CONFIG:-config/development.toml}
PYTHONPATH=src exec python -m preference_optimization_lab serve "$@"
