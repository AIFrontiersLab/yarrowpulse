"""Result/Outbox Storage service.

Role: ``enrich``. Annotates candidates with structural features and collapses exact duplicates.

Responsibility (from the architecture specification):
    Stores adaptation results and prepares them for dispatch.

The service specialises :class:`EnrichStage` and wraps it with this
component's contract checks, metrics, and per-run report.
"""

from __future__ import annotations

from preference_optimization_lab.components.result_outbox_storage.config import CONFIG, ResultOutboxStorageConfig
from preference_optimization_lab.components.result_outbox_storage.models import ResultOutboxStorageInput, ResultOutboxStorageReport
from preference_optimization_lab.components.result_outbox_storage.validators import validate_input, validate_output
from preference_optimization_lab.stages.enrich import EnrichStage

METRIC_PREFIX = "component_result_outbox_storage"
RUNS = f"{METRIC_PREFIX}_runs_total"
CANDIDATES_OUT = f"{METRIC_PREFIX}_candidates_out"
REMOVED = f"{METRIC_PREFIX}_removed_total"


def record_metrics(metrics, report: ResultOutboxStorageReport) -> None:
    if metrics is None:
        return
    metrics.inc(RUNS)
    metrics.observe(CANDIDATES_OUT, report.candidates_out)
    if report.removed:
        metrics.inc(REMOVED, len(report.removed))


class ResultOutboxStorageService(EnrichStage):
    def __init__(self, services, config: ResultOutboxStorageConfig = CONFIG) -> None:
        super().__init__(config.name, services, description=config.responsibility)
        self.config = config

    def process(self, ctx) -> None:
        validate_input(ctx, self.config)
        before = ResultOutboxStorageInput.from_context(ctx)
        super().process(ctx)
        if ctx.halted and not ctx.candidates:
            report = ResultOutboxStorageReport.diff(self.name, before, [], halted=True)
        else:
            validate_output(ctx, before, self.config)
            report = ResultOutboxStorageReport.diff(self.name, before, [c.doc_id for c in ctx.candidates])
        ctx.metadata.setdefault("reports", {})[self.name] = report.to_dict()
        record_metrics(self.services.metrics, report)

    def describe(self) -> dict:
        info = super().describe()
        info.update({"display_name": self.config.display_name, "interface": self.config.interface})
        return info
