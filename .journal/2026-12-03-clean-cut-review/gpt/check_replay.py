"""Recompute which branches and time points are actually compared in replay."""
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(".journal/2026-12-03-deep-search-followup")
JOB = ROOT / "leonardo"
SLATE = ROOT.parent / "2026-12-02-deeper-search/overnight/protected-selection/f4-c1-slate.json"


def record(name):
    with np.load(JOB / f"{name}.npz", allow_pickle=False) as raw:
        return {key: raw[key] for key in raw.files}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rank(values, row):
    return int(np.where(np.lexsort((np.arange(values.size), values)) == row)[0][0] + 1)


def compare_snapshots(groups):
    manifest = {}
    for line in (JOB/"terminal-sha256-20261203T111043+0100").read_text().splitlines():
        sha,name = line.split(maxsplit=1)
        manifest[name.strip()] = sha
    result = {}
    for step in (50,82,150,300):
        long_label = f"canonical-{step}"
        assert manifest[long_label+".npz"]==digest(JOB/(long_label+".npz"))
        raw = record(long_label)
        result[step] = {}
        for arm in groups:
            if arm == "canonical":
                continue
            name = f"{arm}-{step}"
            assert manifest[name+".npz"]==digest(JOB/(name+".npz"))
            short = record(name)
            where = np.array([np.flatnonzero(raw["ids"]==v)[0] for v in short["ids"]])
            result[step][arm] = {field: bool(np.array_equal(raw[field][where], values))
                                 for field,values in short.items() if field!="ids"}
    return result


def main():
    result = json.loads((JOB / "result.json").read_text())
    terminal = json.loads((JOB / "terminal.json").read_text())
    assert terminal["result_sha256"] == digest(JOB / "result.json")
    assert result["checkpoint_sha256"] == digest(JOB / "checkpoint.npz")
    groups = {name: record(f"{name}-complete") for name in result["hashes"]}
    for name in groups:
        assert result["hashes"][name] == digest(JOB / f"{name}-complete.npz")
    canonical = groups["canonical"]
    rows = {}
    for name, a in groups.items():
        ids = a["ids"]
        rows[name] = {"n_rows": len(ids), "has_75": 75 in ids,
                      "max_abs_delta": {},
                      "max_gradient_nonfinite": int(a["gradient_nonfinite"].max())}
        for field in ("current", "merit_history"):
            data, ref = a[field], canonical[field][:, ids]
            active = np.isfinite(data) & (data < 1000)
            ref_active = np.isfinite(ref) & (ref < 1000)
            assert np.array_equal(active, ref_active)
            rows[name]["max_abs_delta"][field] = float(np.max(np.abs(data[active]-ref[active]), initial=0))
    x = record("checkpoint")
    shadow = json.loads(SLATE.read_text())
    merit = canonical["merit_history"]
    wins = {}
    for name, ids in (
        ("canonical", canonical["ids"]), ("audition", x["audition"]),
        ("slope", x["slope"]), ("shadow", shadow["ids"]),
        ("protected", shadow["protected"]), ("challengers", shadow["ids"][12:]),
    ):
        idx = int(ids[np.argmin(merit[-1, ids])])
        wins[name] = {"row": idx, "merit": float(merit[-1, idx]), "has_75": bool(75 in ids)}
    ranks = {step: rank(merit[step-50], 75) for step in (50, 60, 75, 82, 100, 120, 150, 200, 250, 300)}
    times = {
        str(k): [int((v <= k).sum()), int((v[:101] <= k).sum())]
        for k in (4, 8, 16, 24)
        if (v := np.array([rank(line, 75) for line in merit])).size
    }
    out = {"sha_verified": True, "arm_parity": rows, "winners": wins,
           "retained_state_parity":compare_snapshots(groups),
           "elapsed_s": result.get("seconds"), "row_75_rank": ranks,
           "row_75_steps_inside_rank_over_251_and_first_101": times,
           "row_75_nomination_floor": {
               "step50_loss": float(merit[0, 75]),
               "step50_deterministic_rank": rank(merit[0], 75),
               "original_audition_checkpoint_rank": rank(x["best"], 75),
               "original_improvement_rank_desc": rank(-(x["step20"]-x["best"]), 75),
               "first_in_top16": next(int(i+50) for i, v in enumerate(merit) if rank(v, 75) <= 16),
               "first_in_top4": next(int(i+50) for i, v in enumerate(merit) if rank(v, 75) <= 4),
            }}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
