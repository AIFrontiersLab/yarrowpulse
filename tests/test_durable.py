import pytest
from preference_optimization_lab.durable import submit, drain
from preference_optimization_lab.pipeline import run


def test_recovery(tmp_path):
    path = tmp_path / "jobs.db"
    request = {"query": "demo", "evidence_ids": ["ev-1"], "require_evidence": True}
    result = submit(path, "east", "job", request, run)
    assert result["answer"]["evidence_ids"] == ["ev-1"]
    assert submit(path, "east", "job", request, lambda _: pytest.fail("reran")) == result
    with pytest.raises(ValueError):
        submit(path, "east", "job", {}, run)
    sent = []
    def disconnected(*event):
        sent.append(event)
        raise ConnectionError
    with pytest.raises(ConnectionError):
        drain(path, "east", disconnected)
    drain(path, "west", lambda *e: pytest.fail("wrong tenant"))
    drain(path, "east", lambda *e: sent.append(e))
    drain(path, "east", lambda *e: pytest.fail("already acknowledged"))
    assert sent == [("east", "job", result)] * 2


def test_rollback(tmp_path):
    path = tmp_path / "jobs.db"
    with pytest.raises(ZeroDivisionError):
        submit(path, "east", "job", {}, lambda _: 1 / 0)
    assert submit(path, "east", "job", {"retry": True}, dict) == {"retry": True}
