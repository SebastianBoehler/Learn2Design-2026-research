"""AN1 analysis 5: which parameters sit at their bounds in deep vs shallow endpoints?

Per atlas endpoint design (competition objective, distinct designs) and parameter kind: the fraction at a bound
(reflectivity within 1e-9 of 0 or 1, i.e. |logit| > 20.7; mass, length, power, db within 0.1 % of the range from an
end) and the tuning lock fraction (within 0.01° of a multiple of 180°, ST1's definition). Within each topology with
>= MIN designs: Spearman between the feature and loss (negative = deeper designs have more of it); mean over
topologies with a 95 % bootstrap over topologies.

    .venv/bin/python -m lab.analysis.an1_bounds OUT.json
"""
import json
import sqlite3
import sys

import numpy as np

from lab.analysis import an1_core as C
from lab.analysis.an1_freq import ATLAS, MIN, boot

LOCK = 0.01


def features(X, keys, bounds):
    X = np.atleast_2d(np.asarray(X, float))
    lb, ub = np.asarray(bounds[0]), np.asarray(bounds[1])
    kd = np.array(C.kinds(keys))
    U = (X - lb) / np.maximum(ub - lb, 1e-300)
    out = {}
    r = kd == "reflectivity"
    out["refl_at_0"] = (X[:, r] < 1e-9).mean(1)
    out["refl_at_1"] = (X[:, r] > 1 - 1e-9).mean(1)
    for k in ("mass", "length", "power", "db"):
        m = kd == k
        if m.any():
            out[f"{k}_at_lo"] = (U[:, m] < 1e-3).mean(1)
            out[f"{k}_at_hi"] = (U[:, m] > 1 - 1e-3).mean(1)
    t = kd == "tuning"
    out["tuning_locked"] = (np.abs(((X[:, t] + 90.0) % 180.0) - 90.0) < LOCK).mean(1)
    return out


def main(out):
    con = sqlite3.connect(ATLAS)
    rows = con.execute("select d.design, d.topology_seed, d.loss, r.x from designs d join runs r on r.design = "
                       "d.design where d.feasible = 1 and r.x is not null group by d.design").fetchall()
    by = {}
    for des, seed, loss, x in rows:
        by.setdefault(seed, []).append((loss, json.loads(x)))
    rho, means = {}, {}
    for seed, v in by.items():
        if len(v) < MIN:
            continue
        top = C.topology(seed)
        L = np.array([a for a, _ in v])
        F = features([b for _, b in v], top["keys"], top["bounds"])
        deep = L <= np.percentile(L, 25)
        for k, f in F.items():
            means.setdefault(k, []).append((f[deep].mean(), f[~deep].mean()))
            if np.ptp(f) > 0:
                rho.setdefault(k, []).append(C.spearman(f, L))
    res = {}
    for k in rho:
        m, lo, hi = boot(np.array(rho[k])[:, None])
        mm = np.array(means[k])
        res[k] = dict(n=len(rho[k]), rho=float(m[0]), lo=float(lo[0]), hi=float(hi[0]),
                      frac_deep_quartile=float(mm[:, 0].mean()), frac_rest=float(mm[:, 1].mean()))
    open(out, "w").write(json.dumps(res, indent=1))
    for k, r in sorted(res.items(), key=lambda kv: kv[1]["rho"]):
        print(f"{k:16s} n={r['n']:2d} rho {r['rho']:+.2f} [{r['lo']:+.2f},{r['hi']:+.2f}]  "
              f"deep quartile {r['frac_deep_quartile']:.2f} rest {r['frac_rest']:.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
