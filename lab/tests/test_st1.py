"""ST1 (lab/st1): hop variants, power-margin patch, job lines and lock fraction."""
import importlib.util, json, shlex
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]


def _load(name):
    """Load lab/st1/<name>.py under a unique module name (lab/ has several campaign.py/runner.py modules)."""
    spec = importlib.util.spec_from_file_location(f"st1_{name}", ROOT / "lab/st1" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


hop, runner, diagnose = _load("hop"), _load("runner"), _load("diagnose")


def _keys():
    names = ["mr32", "ml33", "m10", "m20", "m30", "center12"]
    return [f"'{n}'|'{p}'" for n in names for p in ("reflectivity", "tuning")]


def test_hops_shift_bright_and_lock_dark():
    keys = _keys()
    x0 = np.zeros(len(keys))
    x0[1], x0[3] = 360.0, -360.0  # mr32, ml33 tunings at a lock on the bound
    lb, ub = np.full(len(keys), -360.0), np.full(len(keys), 360.0)
    hard = {"mr32": 3.5e6, "ml33": 3.5e6, "m10": 10.0, "m20": 0.0, "m30": 5.0}
    out = hop.hops(x0, keys, lb, ub, hard, ["mr32|ml33"], seed=1)
    assert len(out) == 3 * hop.N_EACH
    ti = hop.tuning_index(keys)
    assert "center12" not in ti
    for desc, x in out:
        kind = desc.split(":")[0]
        changed = {k for k, i in ti.items() if x[i] != x0[i]}
        if kind in ("unlock", "swap"):
            assert changed & {"mr32", "ml33"}
            assert x[1] in (360.0, 270.0) and x[3] in (-360.0, -270.0)
        if kind in ("relock", "swap"):
            dark = changed & {"m10", "m20", "m30"}
            assert len(dark) == 2 and all(abs(x[ti[m]]) == 360.0 for m in dark)
        assert np.all(x[[i for i, k in enumerate(keys) if "reflectivity" in k]] == 0)


def test_apply_margin_scopes(monkeypatch):
    import dfbench.problems.base_problem as bp
    for n in runner.NAMES["all"]:
        monkeypatch.setattr(bp, n, getattr(bp, n))
    h, s, d = bp.HARD_SIDE_POWER_THRESHOLD, bp.SOFT_SIDE_POWER_THRESHOLD, bp.DETECTOR_POWER_THRESHOLD
    rec = runner.apply_margin(2.0, "hard")
    assert (rec["hard"], rec["soft"], rec["detector"]) == (2 * h, s, d)
    rec = runner.apply_margin(1.5, "all")
    assert (rec["hard"], rec["soft"], rec["detector"]) == (3 * h, 1.5 * s, 1.5 * d)
    with pytest.raises(ValueError):
        runner.apply_margin(0.0, "all")


def test_designs_from(tmp_path):
    r = tmp_path / "result.json"
    r.write_text(json.dumps(dict(topology_seed=7, best=-0.5, best_bounded=[1.0, 2.0], status="success")))
    p = runner.designs_from(r, tmp_path / "out")
    row = json.loads(Path(p).read_text())
    assert row["topology_seed"] == 7 and row["best_bounded"] == [1.0, 2.0]
    r.write_text(json.dumps(dict(topology_seed=7, status="failed")))
    with pytest.raises(SystemExit):
        runner.designs_from(r, tmp_path / "out2")


def test_wave_lines():
    camp = _load("campaign")
    s = dict(case="r4-c3", topology_seed=11, optimizer_seed=5)
    w = camp.waves(s)
    assert [len(w[k]) for k in ("w1", "w2", "w3")] == [4, 3, 2]
    for line in w["w1"] + w["w2"] + w["w3"]:
        tok = shlex.split(line)
        name, kill, script, rest = tok[0], int(tok[1]), tok[2], tok[3:]
        assert script in ("runner.py", "stages.py") and kill > 0 and f"@R/{name}" in rest
        tail = rest[rest.index("--") + 1:]
        assert tail[tail.index("--topology-seed") + 1] == "11"
        if script == "runner.py":
            assert ("--designs-from" in rest) != ("--designs" in tail)
    assert "--margin 2 --scope hard" in w["w1"][2] and "--min-u 0" in w["w1"][3]
    assert "@R/r2-2-c3/result.json" in w["w3"][1] and "1.6,1.3,1.1,1.0" in w["w3"][1]


def test_lock_fraction():
    keys = ["'a'|'tuning'", "'a'|'reflectivity'", "'b'|'tuning'", "'c'|'tuning'"]
    x = [360.004, 0.3, -179.995, 45.0]
    assert diagnose.lock_fraction(keys, x) == pytest.approx(2 / 3)
