"""GM1 follow-up (Dec 1): do GM1's model samples start deeper than the starts they would replace in BASE, its 256
fresh random resonant starts? GM1 compared samples only with lib-v5 transplants (and lost on 10/10 targets).

Same protocol as GM1 (lab/gm1/gm_sweep.py, unchanged): every start gets 300 Adam steps of S2fT's audition update, the
best 64 per arm continue to 1500. Arms of 256 starts each (BASE's fresh slot), all on one GPU per target:
  fresh  BASE's own fresh_starts rule (lab/ct1/global_phase.py), seeded as hx5_runner does for optimizer seed 1
  gm     a random 256 of GM1's existing model samples (starts-xf3/<case>.npz arm_gm; loss condition -0.8)
  lib    a random 256 of the lib-v5 transplants in the same file (context only)
Targets: four held-out fresh-3 topologies (f3-c2..f3-c5; their C4 orbits are in neither lib-v5 nor GM1's training
data), one Leonardo node (aifac_p02_1675), using GM1's gm1.sbatch and its src/ tree (synced by lab/gm1/leonardo.py).
Decision rule (stated before launch, docs/research/2026-12-01-gm1-fresh-check.md): primary = gm - fresh in the best
merit at 1500 steps, paired over the targets, mean with bootstrap 95 % CI; the mixed-start method is built only if
that CI lies below 0. Secondary (reported, not decisive): 300 steps, 8th best at 1500, continued starts below 0.

    .venv/bin/python -m lab.gm1.fresh_check build | submit | status | pull | readout
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "lab/hx1"))
F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/gm1-20261129"
OUT = DATA / "fresh-check"
TAG, N, CASES = "gmf", 256, ("f3-c2", "f3-c3", "f3-c4", "f3-c5")
SAT = 2e-6  # TUNING_SAT, checked against lab/hx1/context.py in build()


def cases():
    cs = json.loads((F2 / "data/hx3-20261128/fresh3-cases.json").read_text())["cases"]
    return [c for c in cs if c["case"] in CASES]


def fresh(n, lb, ub, tm, seed):
    """lab/ct1/global_phase.fresh_starts, with hx5_runner's optimizer-seed fold (seed + (o << 32), o = 1)."""
    rng = np.random.default_rng([20261127, int(seed) + (1 << 32)])
    X = lb + (ub - lb) * rng.random((n, len(lb)))
    s = np.where(rng.random((n, int(tm.sum()))) < 0.5, -1.0, 1.0)
    X[:, tm] = s * 360.0 * (1.0 - 2.0 * SAT)
    return X


def build():
    import context
    assert abs(context.TUNING_SAT - SAT) < 1e-12, context.TUNING_SAT
    from lab.agentkit import design as D
    OUT.mkdir(parents=True, exist_ok=True)
    for c in cases():
        S = np.load(DATA / f"starts-xf3/{c['case']}.npz")
        keys = [str(k) for k in S["keys"]]
        lb, ub = D.bounds(c["topology_seed"])
        assert len(lb) == len(keys)
        tm = np.array([k.endswith("'tuning'") for k in keys])
        assert np.allclose(lb[tm], -360.0) and np.allclose(ub[tm], 360.0)
        rng = np.random.default_rng([20261201, c["topology_seed"]])
        np.savez(OUT / f"{c['case']}.npz", keys=S["keys"], target=S["target"],
                 arm_fresh=fresh(N, lb, ub, tm, c["topology_seed"]),
                 arm_gm=S["arm_gm"][rng.choice(len(S["arm_gm"]), N, replace=False)],
                 arm_lib=S["arm_lib"][rng.choice(len(S["arm_lib"]), N, replace=False)])
        print(c["case"], "starts written", flush=True)


def submit():
    import cluster as HX
    from lab.gm1 import leonardo as GL
    rec = OUT / "jobs.json"
    if rec.exists():
        raise SystemExit(f"already submitted: {rec.read_text()}")
    rsrc, rruns = GL.RSRC, f"{GL.RRUNS}/{TAG}"
    HX.ssh(f"umask 077; mkdir -p {rsrc}/starts/{TAG} {rruns} {GL.RRUNS}/logs")
    GL.rs(sorted(OUT.glob("*.npz")), f"{HX.HOST}:{rsrc}/starts/{TAG}/")
    lines = [f"{TAG}-{c['case']} {c['topology_seed']} {rsrc}/starts/{TAG}/{c['case']}.npz {rruns}/{c['case']}.json"
             for c in cases()]
    jf = OUT / "jobs.txt"
    jf.write_text("\n".join(lines) + "\n")
    GL.rs([jf], f"{HX.HOST}:{rsrc}/jobs/{TAG}-jobs.txt")
    out = HX.retry(HX.ssh, f"cd {rsrc} && sbatch --parsable --time=04:00:00 gm1.sbatch {rsrc}/jobs/{TAG}-jobs.txt")
    jid = out.strip().split(";")[0]
    assert jid.isdigit(), out
    rec.write_text(json.dumps(dict(id=jid, gpus=len(lines), lines=lines, submitted=time.strftime("%FT%T%z")), indent=1))
    print("submitted", jid, flush=True)


def status():
    import cluster as HX
    jid = json.loads((OUT / "jobs.json").read_text())["id"]
    print(HX.ssh(f"sacct -j {jid} -X -n -o JobID,State,Elapsed,ExitCode"))


def pull():
    import cluster as HX
    from lab.gm1 import leonardo as GL
    (OUT / "raw").mkdir(exist_ok=True)
    GL.rs([f"{HX.HOST}:{GL.RRUNS}/{TAG}/"], str(OUT / "raw") + "/")
    print(len(list((OUT / "raw").glob("*.json"))), "results")


def stats(a):
    c, d = a["curve"], np.sort(np.asarray(a["deep_curve"]["1500"]))
    return dict(b300=min(c["300"]), b1500=float(d[0]), e8=float(d[7]), below0=int((d < 0).sum()))


def boot(x, n=10000):
    x = np.asarray(x, float)
    m = np.random.default_rng(0).choice(x, (n, len(x))).mean(1)
    return float(x.mean()), [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def readout():
    rows = {}
    for p in sorted((OUT / "raw").glob("*.json")):
        r = json.loads(p.read_text())
        rows[p.stem] = {arm: stats(v) for arm, v in r["arms"].items()}
    res = dict(targets=sorted(rows), per_target=rows)
    for other in ("fresh", "lib"):
        for k in ("b1500", "b300", "e8"):
            res[f"gm-{other} {k}"] = boot([rows[t]["gm"][k] - rows[t][other][k] for t in rows])
    res["below0"] = {arm: float(np.mean([rows[t][arm]["below0"] for t in rows])) for arm in ("gm", "fresh", "lib")}
    lo, hi = res["gm-fresh b1500"][1]
    res["decision"] = "build mixed-start method" if hi < 0 else "stop: gm does not clearly beat fresh at 1500 steps"
    (OUT / "readout.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "per_target"}, indent=1))


if __name__ == "__main__":
    {"build": build, "submit": submit, "status": status, "pull": pull, "readout": readout}[sys.argv[1]]()
