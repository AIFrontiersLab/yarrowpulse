"""Contract tests for the Preference Processor component (role: answer)."""

import pytest

from preference_optimization_lab.components.preference_processor import CONFIG, ROLE, build
from preference_optimization_lab.components.preference_processor.errors import PreferenceProcessorContractViolation
from preference_optimization_lab.components.preference_processor.models import PreferenceProcessorInput, PreferenceProcessorReport
from preference_optimization_lab.components.preference_processor.validators import validate_input, validate_output
from preference_optimization_lab.domain.models import Candidate, PipelineContext, Request


def _ctx(candidates, **request):
    req = Request.from_dict({"query": "evidence retrieval policy", **request})
    return PipelineContext(run_id="run_test", request=req, candidates=candidates)


def _cands():
    return [
        Candidate("d1", "evidence retrieval policy overview", prior_score=0.9, score=0.9, classification="public"),
        Candidate("d2", "unrelated cooking notes", prior_score=0.5, score=0.5, classification="internal"),
        Candidate("d3", "retrieval evidence and policy controls", prior_score=0.7, score=0.7, classification="internal"),
    ]


def test_role_and_name(services):
    stage = build(services)
    assert ROLE == "answer"
    assert stage.name == CONFIG.name == "preference_processor"
    assert stage.describe()["display_name"] == 'Preference Processor'


def test_process_records_report(services):
    stage = build(services)
    ctx = _ctx(_cands())
    stage.process(ctx)
    report = ctx.metadata["reports"]["preference_processor"]
    assert report["stage"] == "preference_processor"
    assert report["candidates_in"] == 3
    assert services.metrics.counter("component_preference_processor_runs_total") == 1


def test_output_has_no_duplicate_ids(services):
    stage = build(services)
    ctx = _ctx(_cands())
    stage.process(ctx)
    ids = [c.doc_id for c in ctx.candidates]
    assert len(ids) == len(set(ids))


def test_input_bound_is_enforced():
    from dataclasses import replace

    ctx = _ctx(_cands())
    with pytest.raises(PreferenceProcessorContractViolation):
        validate_input(ctx, replace(CONFIG, max_input_candidates=1))


def test_unknown_ids_rejected_unless_allowed():
    from dataclasses import replace

    ctx = _ctx(_cands())
    before = PreferenceProcessorInput(query="q", candidate_ids=("d1",))
    strict = replace(CONFIG, may_introduce_ids=False, enforce_sorted_output=False)
    with pytest.raises(PreferenceProcessorContractViolation):
        validate_output(ctx, before, strict)
    validate_output(ctx, before, replace(strict, may_introduce_ids=True))


def test_report_diff():
    report = PreferenceProcessorReport.diff("preference_processor", PreferenceProcessorInput("q", ("a", "b")), ["b", "c"])
    assert report.added == ("c",)
    assert report.removed == ("a",)
    assert report.to_dict()["candidates_out"] == 2
