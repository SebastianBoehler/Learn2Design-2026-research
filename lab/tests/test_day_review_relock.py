"""Analytic state/clock/trace checks; never instantiate the real Objective."""
from pathlib import Path
from types import SimpleNamespace
import hashlib
import json

import numpy as np
import pytest

from lab.day_review_20261010.candidates.build_relock import (
    ANCHOR, BASE, EXPECTED, HOOK, PREPARE, source_text,
)
from lab.day_review_20261010.candidates.relock import phase_relock


BOUNDS = np.array([[-10.0, 0.0, -10.0, 0.0], [10.0, 20.0, 10.0, 100.0]])
CONTEXT = SimpleNamespace(topology_string="target",
    optimization_pairs=[("mirror-a", "tuning"), ("mirror-a", "mass"),
                        ("mirror-b", "tuning"), ("arm", "length")])
ENTRIES = [dict(topology=f"donor-{i}", loss=loss, kv={})
           for i, loss in enumerate([-.4, -.6, -.8, -.7, -.5, -.2])]


def to_unbounded(points):
    unit = (points - BOUNDS[0]) / (BOUNDS[1] - BOUNDS[0])
    return np.log(unit / (1 - unit))


class Donors:
    def __init__(self):
        self._donor_cache = {}
        self.names = []

    def transplant(self, context, name, index):
        self.names.append(name)
        assert context is CONTEXT and index == -1
        return np.array([0.0, 7.0, 0.0, 12.0])


class AnalyticObjective:
    bounds = BOUNDS
    n_params = 4

    def __init__(self, call_seconds=1.0, feasibility=None, invalid_loss=False):
        self.time_elapsed = 110.0
        self.call_seconds = call_seconds
        self.feasibility = feasibility
        self.invalid_loss = invalid_loss
        self.calls = []

    @property
    def budget_exceeded(self):
        return self.time_elapsed >= 14400.0

    def vmap_value_aux(self, points):
        self.calls.append(points.copy())
        bounded = BOUNDS[0] + (BOUNDS[1] - BOUNDS[0]) / (1 + np.exp(-points))
        loss = (bounded[:, 0] - .7) ** 2 + (bounded[:, 2] + 1.2) ** 2
        feasible = (self.feasibility(bounded) if self.feasibility else
                    np.ones(len(points), dtype=bool))
        if self.invalid_loss:
            loss[bounded[:, 0] > 0] = np.nan
        self.time_elapsed += self.call_seconds
        return loss, dict(is_feasible=feasible, penalty=np.zeros(len(points)))


def run(obj=None, entries=None):
    obj = obj or AnalyticObjective()
    algorithm = SimpleNamespace(best_feasible_loss_algo=np.inf, phase_log=[])
    donors = Donors()
    result = phase_relock(algorithm, obj, donors, to_unbounded, CONTEXT,
                          entries if entries is not None else ENTRIES)
    return result, algorithm.relock_trace, obj, algorithm, donors


def test_relock_changes_only_tuning_and_retains_measured_improvement():
    result, trace, obj, algorithm, donors = run()
    initial = to_unbounded(np.array([[0.0, 7.0, 0.0, 12.0]]))[0]
    assert result.shape == (4, 4)
    assert np.array_equal(result[:, [1, 3]], np.tile(initial[[1, 3]], (4, 1)))
    for batch in obj.calls:
        assert np.array_equal(batch[:, [1, 3]], np.tile(initial[[1, 3]], (8, 1)))
    baseline = next(s["loss"] for s in trace["samples"] if s["stage"] == "baseline")
    assert all(c["final_loss"] < baseline for c in trace["candidates"])
    assert algorithm.best_feasible_loss_algo == min(s["loss"] for s in trace["samples"]
        if s["feasible"] and s["loss"] is not None)
    assert donors.names == ["endpoint-library:2", "endpoint-library:3",
                            "endpoint-library:1", "endpoint-library:4"]


def test_trace_covers_every_logged_call_padding_and_admission():
    _, trace, obj, _, _ = run()
    assert trace["actual_samples"] == 8 * len(obj.calls)
    assert trace["call_count"] == len(obj.calls)
    assert trace["unpadded_samples"] < trace["actual_samples"]
    samples = {s["sample_id"]: s for s in trace["samples"]}
    for admission in trace["admissions"]:
        sample = samples[admission["sample_id"]]
        assert sample["feasible"] and sample["timely_for_admission"] and not sample["padded"]
        assert admission["loss"] == sample["loss"]
    assert json.loads(json.dumps(trace, allow_nan=False)) == trace


def test_projected_tuning_probes_do_not_wrap_bounds():
    class BoundDonors(Donors):
        def transplant(self, context, name, index):
            return np.array([9.999, 7.0, -9.999, 12.0])
    obj = AnalyticObjective()
    algorithm = SimpleNamespace(best_feasible_loss_algo=np.inf, phase_log=[])
    phase_relock(algorithm, obj, BoundDonors(), to_unbounded, CONTEXT, ENTRIES)
    phase_samples = [s for s in algorithm.relock_trace["samples"] if "bounded_value" in s]
    assert phase_samples
    assert all(-10 <= s["bounded_value"] <= 10 for s in phase_samples)
    assert all(s["bounded_value"] > 7 for s in phase_samples if s["parameter_index"] == 0)
    assert all(s["bounded_value"] < -7 for s in phase_samples if s["parameter_index"] == 2)


def test_infeasible_and_nonfinite_probes_cannot_supply_repairs():
    result, trace, _, _, _ = run(AnalyticObjective(feasibility=lambda b: b[:, 0] <= 0,
                                                  invalid_loss=True))
    assert result.shape == (4, 4)
    assert np.all(result[:, 0] <= 0)
    assert any(s["loss"] is None for s in trace["samples"])
    assert json.dumps(trace, allow_nan=False)
    for decision in trace["admissions"]:
        sample = trace["samples"][decision["sample_id"]]
        assert sample["feasible"] and sample["loss"] is not None


def test_clock_stops_new_calls_and_marks_an_unexpected_overrun():
    _, trace, obj, _, _ = run(AnalyticObjective(call_seconds=100))
    assert len(obj.calls) == 2
    assert trace["spent_seconds"] == 200
    assert trace["cap_overrun_seconds"] == 0
    result, trace, obj, _, _ = run(AnalyticObjective(call_seconds=301))
    assert len(obj.calls) == 1 and result.shape == (0, 4)
    assert trace["cap_overrun_seconds"] == 1
    assert not any(s["timely_for_admission"] for s in trace["samples"])


def test_own_topology_never_selected_and_transplant_failure_surfaces():
    entries = [dict(e) for e in ENTRIES]
    entries[2]["topology"] = "target"
    _, trace, _, _, donors = run(entries=entries)
    assert "endpoint-library:2" not in donors.names
    assert all(c["source_topology"] != "target" for c in trace["candidates"])
    class BrokenDonors(Donors):
        def transplant(self, context, name, index):
            raise ValueError("mapping failed")
    with pytest.raises(ValueError, match="mapping failed"):
        phase_relock(SimpleNamespace(), AnalyticObjective(), BrokenDonors(),
                     to_unbounded, CONTEXT, ENTRIES)


def test_patch_requires_exact_frozen_source_and_preserves_native_clock():
    original = (BASE / "submission.py").read_text()
    assert hashlib.sha256(original.encode()).hexdigest() == EXPECTED
    generated = source_text(original)
    assert generated.count(HOOK) == 1
    assert generated.count(PREPARE) == 1
    assert generated.index("relocked = phase_relock") < generated.index("t0, clock0 = time.perf_counter()")
    assert generated.index("relocked = phase_relock") < generated.index("if self.ma_corpus_top > 0:")
    assert "Z = np.concatenate([Z, relocked])" in generated
    assert "def phase_relock" in generated
    assert generated.count("obj.start_logging()") == original.count("obj.start_logging()")
    assert generated.count("prog = obj.budget_progress_fraction") == original.count("prog = obj.budget_progress_fraction")
    compile(generated, "L-submission.py", "exec")
    with pytest.raises(ValueError, match="exact frozen"):
        source_text(original.replace(ANCHOR, ""))
