"""Recompute the frozen radius and fit decisions from retained local probes."""

from hashlib import sha256
from itertools import product
import json
from math import isclose, isfinite
from pathlib import Path

from lab.agentkit.paths import RAW


HERE = Path(__file__).resolve().parent
RADII = (1e-6, 1e-5, 1e-4, .001, .005, .01, .02)


def load(path):
    raw = path.read_bytes()
    return json.loads(raw), sha256(raw).hexdigest()


def verify_case(case):
    archived, source_sha = load(RAW / "b093-i000-screen-leo" / case / "result.json")
    scan, scan_sha = load(HERE / f"radius-{case}.json")
    fit, fit_sha = load(HERE / f"adaptive-fit-{case}.json")
    assert scan["case"] == fit["case"] == case
    assert scan["source_sha256"] == source_sha
    assert scan["topology_seed"] == archived["topology_seed"]
    assert fit["scan_sha256"] == scan_sha
    rows = scan["rows"]
    grid = set(product((1.0, .99), range(4), RADII))
    assert len(rows) == len(grid)
    assert {(r["laser_factor"], r["direction"], r["radius"]) for r in rows} == grid
    for factor in (1.0, .99):
        arm = [r for r in rows if r["laser_factor"] == factor]
        assert len({(r["zero_feasible"], r["zero_loss"]) for r in arm}) == 1
        if factor == 1.0:
            assert arm[0]["zero_feasible"] and abs(arm[0]["zero_loss"] - archived["best"]) < 1e-4
    for row in rows:
        assert all(isfinite(row[key]) for key in ("loss", "zero_loss", "response_error"))
    eligible = [
        r for r in rows
        if r["direction"] == 3 and r["zero_feasible"] and r["feasible"]
        and .02 <= r["response_error"] <= .25 and r["loss"] <= r["zero_loss"] + .10
    ]
    chosen = min(eligible, key=lambda row: abs(row["response_error"] - .10))
    assert chosen == scan["fit_candidate"] == fit["candidate"]
    assert fit["state"] == "completed" and set(fit["arms"]) == {"joint", "sequential"}
    assert fit["degree_scale"] == chosen["radius"] / .02
    reference = fit["reference_loss"]
    assert abs(reference - chosen["zero_loss"]) <= 1e-6
    arms = {}
    for mode, arm in fit["arms"].items():
        probes = arm["rows"]
        assert len(probes) == 64
        start = probes[0]
        assert start["feasible"] and start["tunings"] == [0, 0, 0]
        assert abs(start["loss"] - chosen["loss"]) <= 1e-6
        assert isclose(start["residual"], chosen["response_error"], rel_tol=0, abs_tol=1e-6)
        for probe in probes:
            assert isfinite(probe["residual"]) and isfinite(probe["loss"])
            assert len(probe["tunings"]) == 3 and all(abs(x) <= .08 for x in probe["tunings"])
        qualified = [
            p for p in probes if p["feasible"] and p["residual"] <= .1 * start["residual"]
            and p["loss"] <= reference + .01
        ]
        assert bool(qualified) == arm["passed"]
        best = min(qualified, key=lambda p: p["residual"])
        arms[mode] = dict(
            seconds=arm["seconds"], probes=len(probes), qualifying_probes=len(qualified),
            best=best, error_recovered_fraction=1 - best["residual"] / start["residual"],
            loss_delta=best["loss"] - reference,
        )
    return dict(case=case, source_sha256=source_sha, scan_sha256=scan_sha,
                fit_sha256=fit_sha, scan_seconds=scan["seconds"], scan_probes=len(rows),
                eligible_radii=len(eligible), candidate=chosen, reference_loss=reference, arms=arms)


if __name__ == "__main__":
    print(json.dumps([verify_case(case) for case in ("r3-c1-s2", "r3-c3-s2")], indent=2))
