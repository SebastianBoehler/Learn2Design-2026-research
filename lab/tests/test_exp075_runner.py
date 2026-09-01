from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from lab.campaigns.runtime_provenance import canonical_fingerprint
from lab.experiments.exp075 import protocol, runner


def _provenance() -> dict:
    sources = {"dfbench": "a" * 64, "differometor": "b" * 64}
    packages = {"dfbench": {}, "differometor": {}}
    evaluator = canonical_fingerprint({"packages": packages, "sources": sources})
    payload = {
        "schema": "learn2design.runtime-provenance.v1",
        "packages": packages,
        "evaluator_sources": sources,
        "evaluator_fingerprint": evaluator,
    }
    return payload | {"runtime_fingerprint": canonical_fingerprint(payload)}


def test_runtime_drift_fails_before_objective_construction(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    provenance = _provenance()
    task = protocol.task_id(320, 75_101, 0, protocol.CONTROL)
    destination = tmp_path / "failure.json"
    monkeypatch.setenv("JAX_COMPILATION_CACHE_DIR", str(tmp_path / task))
    monkeypatch.setattr(runner, "require_source", lambda: "c" * 64)
    monkeypatch.setattr(runner, "collect_runtime_provenance", lambda: provenance)
    monkeypatch.setattr(runner, "output_path", lambda *_args: destination)
    monkeypatch.setattr(
        runner,
        "_objective",
        lambda *_args: (_ for _ in ()).throw(AssertionError("Objective must not be constructed")),
    )

    with pytest.raises(ValueError, match="runtime fingerprint drift"):
        runner.run(
            320,
            75_101,
            0,
            protocol.CONTROL,
            expected_runtime="f" * 64,
            expected_evaluator=provenance["evaluator_fingerprint"],
            expected_base="1" * 64,
            expected_fork="2" * 64,
        )

    failure = json.loads(destination.read_text(encoding="utf-8"))
    assert failure["status"] == "failed"
    assert failure["error_type"] == "ValueError"


def test_events_preserve_equal_evaluation_and_reset_indices() -> None:
    class Objective:
        loss_history = [np.array([5.0]), np.array([4.0]), np.array([3.0])]
        is_feasible_history = [np.array([True]), np.array([False]), np.array([True])]
        time_steps = [1.0, 2.0, 3.0]

    events = runner._events(Objective())
    diagnostics = runner._enrich_diagnostics(
        {
            "reset_events": [{"threshold": 0.2, "scored_seconds": 2.5}],
        },
        events,
    )

    assert [event["eval_count"] for event in events] == [1, 2, 3]
    assert diagnostics["reset_events"][0]["eval_count_before_reset"] == 2
    assert diagnostics["reset_events"][0]["best_feasible_loss_before_reset"] == 5.0
