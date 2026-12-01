"""AN1: power shares only (hard-side carrier power per component as prune.power_report, but with the simulation
jitted: ~0.04 s instead of ~50 s per design on a loaded CPU; no carrier trace), for the valley metric. Same hard_MW
rounding and > 0.1 MW cut as lab/st1/diagnose.py. `--check N` compares N designs against prune.power_report.
Cache: fused2/data/an1-20261201/share-cache/<diag_key>.json (an1_core.diag falls back to it).

    .venv/bin/python -m lab.analysis.an1_share POINTS.jsonl [TOPOLOGY_SEED ...] [--check=N]
"""
import contextlib
import json
import sys

import numpy as np

from lab.agentkit import design as D
from lab.agentkit import paths as P

CACHE = P.CAMPAIGN_DATA / "an1-20261201" / "share-cache"


def reporter(problem):
    import jax
    import jax.numpy as jnp
    import prune
    from differometor.components import power_detector
    f = jax.jit(lambda x: power_detector(prune.simulate(**{**problem._q_arrays, "optimized_parameters": x})[0]))
    ports = problem._q_metadata[4]

    def rep(x):
        pw = np.asarray(f(jnp.asarray(x, jnp.float64))).ravel()
        out = {}
        for k, v in ports.items():
            out.setdefault(prune.component_of(k), {}).setdefault(k.split(".")[1], []).append(float(pw[v]))
        res = {}
        for c, sd in out.items():
            a = max(sd.get("left", [0]) + sd.get("top", [0]))
            b = max(sd.get("right", [0]) + sd.get("bottom", [0]))
            res[c] = (max(a, b), min(a, b))
        return res
    return rep


def main(points, seeds, check=0):
    sys.path.append(str(P.F2))
    import jax
    jax.config.update("jax_enable_x64", True)
    from dfbench.problems import UIFOProblem
    CACHE.mkdir(parents=True, exist_ok=True)
    pts = [json.loads(l) for l in open(points)]
    seeds = seeds or sorted({e["topology_seed"] for e in pts})
    for seed in seeds:
        todo = {}
        for e in pts:
            k = D.diag_key(e)
            if e["topology_seed"] == seed and not (P.DIAG / f"{k}.json").exists() and not (CACHE / f"{k}.json").exists():
                todo[k] = e
        if not todo:
            continue
        with contextlib.redirect_stdout(sys.stderr):
            p = UIFOProblem(size=3, topology_seed=seed)
        power_report = reporter(p)
        if check:
            from prune import power_report as ref
            for e in list(todo.values())[:check]:
                a, b = power_report(e["x"]), ref(p, np.asarray(e["x"], float))
                err = max(abs(a[c][0] - b[c][0]) / max(b[c][0], 1.0) for c in b)
                print(f"check {seed}: max rel err {err:.2e}", flush=True)
                assert err < 1e-9
        for k, e in todo.items():
            rep = power_report(np.asarray(e["x"], float))
            hard = sorted(((v[0], c) for c, v in rep.items()), reverse=True)
            (CACHE / f"{k}.json").write_text(json.dumps(dict(label=k, topology_seed=seed, light=True,
                                                             hard_MW=[[c, round(v / 1e6, 4)] for v, c in hard
                                                                      if v > 1e5])))
            print(k, flush=True)


if __name__ == "__main__":
    a = [x for x in sys.argv[2:] if not x.startswith("--check")]
    ck = [int(x.split("=")[1]) for x in sys.argv[2:] if x.startswith("--check=")]
    main(sys.argv[1], [int(s) for s in a], ck[0] if ck else 0)
