"""Recompute the original four-hour all-reflectivity continuation endpoints."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.special import expit

ROOT = Path("run_data/full-retention-20260924/flight-search/arms")


def audit(i):
    path = ROOT/str(i)
    payload = (path/"result.json").read_bytes()
    result = json.loads(payload)
    val = json.loads((path/"validated.json").read_bytes())
    assert val["result_sha256"]==hashlib.sha256(payload).hexdigest()
    assert result["status"]=="success" and result["assignment"]["seconds"]==14400
    curve = json.loads((path/"curve.json").read_bytes())
    cutoff = [q for q in curve if q["seconds"]<=14400.]
    score = min(v for q in cutoff for v, f in zip(q["losses"],q["feasible"],strict=True) if f and np.isfinite(v))
    assert score == result["loss"]
    out = dict(topology_seed=result["assignment"]["topology_seed"], method=result["method"], loss=score,
               elapsed=result["scored_seconds"])
    if result["method"]!="COUPLING":
        return out
    with np.load(path/"coupling-initial.npz") as a, np.load(path/"selected-starts.npz") as s:
        mask = a["reflectivity_mask"]
        initial = expit(s["candidates"][:,mask])
        step0 = expit(a["current_native"][:,mask])
        aa = float(a["current_a"])
        clipped = (initial < aa) | (initial > 1-aa)
        np.testing.assert_allclose(step0, np.clip(initial,aa,1-aa),atol=8.1e-9, rtol=0.)
    with np.load(path/"evaluations-0000.npz") as e:
        local = e["points"][e["gradient_call"] & e["requested"]]
        np.testing.assert_allclose(expit(local[:16,mask]),step0,atol=1e-13)
        delta = np.abs(expit(local[16:32,mask])-step0)
        out.update({"first_wave_clipped_fraction":float(clipped.mean()),
                    "first_post_step_clipped_R_median_delta":float(np.median(delta[clipped])),
                    "first_post_step_clipped_R_max_delta":float(delta[clipped].max()),
                    "first_post_step_unclipped_R_median_delta":float(np.median(delta[~clipped]))})
    ev = (path/"events.jsonl").read_text().splitlines()
    out["transitions"] = sum(json.loads(l).get("event")=="coupling_transition" for l in ev)
    return out


if __name__=="__main__":
    print(json.dumps({i:audit(i) for i in [1,4,6,9,13,16]}, indent=2))
