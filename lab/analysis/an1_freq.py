"""AN1 analysis 2: which frequencies separate deep from shallow endpoint designs?

Unit: distinct feasible endpoint designs in the atlas (competition objective), per topology with >= MIN designs.
loss = mean over the 50 frequencies of lf_k = log10(ours / Voyager)_k, so per topology the OLS slopes
beta_k = d lf_k / d loss average exactly 1 over k: beta_k > 1 means frequency k moves more than average when a design is
deeper. Contrasts (all normalised by their mean so a flat spectrum is 1 everywhere):
  slope      beta_k across all designs of a topology (deep vs shallow, mixed within and between valleys)
  valley     best design of the deepest power-route valley minus best of the second valley
  polish     best design of the deepest valley minus that valley's median design (within-valley refinement)
Intervals: 95 % bootstrap over topologies.

    .venv/bin/python -m lab.analysis.an1_freq OUT.json
"""
import json
import sqlite3
import sys

import numpy as np

from lab.agentkit import paths as P

MIN = 5
ATLAS = P.DATA / "atlas" / "atlas.sqlite"


def load():
    con = sqlite3.connect(ATLAS)
    rows = con.execute("select d.design, d.topology_seed, d.loss, d.basin, f.k, f.hz, f.lf from designs d "
                       "join freq f on f.design = d.design where d.feasible = 1 order by d.design, f.k").fetchall()
    by, hz = {}, {}
    for des, seed, loss, basin, k, h, lf in rows:
        r = by.setdefault(des, dict(design=des, seed=seed, loss=loss, basin=basin, lf=np.full(50, np.nan)))
        r["lf"][k] = lf
        hz[k] = h
    topo = {}
    for des, r in by.items():
        if not np.isnan(r["lf"]).any():
            topo.setdefault(r["seed"], []).append(r)
    return {s: v for s, v in topo.items() if len(v) >= MIN}, np.array([hz[k] for k in sorted(hz)])


def contrasts(designs):
    L = np.array([d["loss"] for d in designs])
    F = np.stack([d["lf"] for d in designs])
    Lc = L - L.mean()
    out = dict(slope=(Lc @ (F - F.mean(0))) / (Lc @ Lc))
    vb = {}
    for d in designs:
        vb.setdefault(d["basin"], []).append(d)
    if len(vb) >= 2 and None not in vb:
        ranked = sorted(vb.values(), key=lambda v: min(x["loss"] for x in v))
        b0 = min(ranked[0], key=lambda x: x["loss"])
        b1 = min(ranked[1], key=lambda x: x["loss"])
        out["valley"] = b0["lf"] - b1["lf"]  # raw differences; pooled with ratio_boot
        if len(ranked[0]) >= 3:
            med = sorted(ranked[0], key=lambda x: x["loss"])[len(ranked[0]) // 2]
            out["polish"] = b0["lf"] - med["lf"]
    return out


def boot(M, n=2000, seed=0):
    M = np.asarray(M)
    rng = np.random.default_rng(seed)
    bs = np.stack([M[rng.integers(0, len(M), len(M))].mean(0) for _ in range(n)])
    return M.mean(0), np.percentile(bs, 2.5, 0), np.percentile(bs, 97.5, 0)


BANDS = ((0, 16), (16, 33), (33, 50))  # 20-108, 121-736, 824-5000 Hz: equal log width, as in the atlas note


def bands(hz):
    return [(np.arange(len(hz)) >= a) & (np.arange(len(hz)) < b) for a, b in BANDS]


def ratio_boot(num, den, n=2000, seed=0):
    """Pooled ratio sum(num)/sum(den) over topologies with a bootstrap over topologies (stable when gaps are small)."""
    num, den = np.asarray(num), np.asarray(den)
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(n):
        i = rng.integers(0, len(den), len(den))
        bs.append(num[i].sum(0) / den[i].sum())
    return num.sum(0) / den.sum(), np.percentile(bs, 2.5, 0), np.percentile(bs, 97.5, 0)


def main(out):
    topo, hz = load()
    per = {s: contrasts(v) for s, v in topo.items()}
    res = dict(hz=hz.tolist(), n_topologies=len(topo), n_designs=sum(len(v) for v in topo.values()), profiles={},
               bands={}, band_edges_hz=[[20, 108], [121, 736], [824, 5000]])
    for key in ("slope", "valley", "polish"):
        M = np.stack([p[key] for p in per.values() if key in p])
        if key == "slope":
            m, lo, hi = boot(M)
            B = np.stack([[row[b].sum() / row.sum() for b in bands(hz)] for row in M])
            bm, blo, bhi = boot(B)
        else:  # profile relative to the mean gap: 1 = this frequency moves by the average amount
            m, lo, hi = ratio_boot(M, M.mean(1))
            bm, blo, bhi = ratio_boot(np.stack([[row[b].sum() for b in bands(hz)] for row in M]), M.sum(1))
        res["profiles"][key] = dict(n=len(M), mean=m.tolist(), lo=lo.tolist(), hi=hi.tolist())
        res["bands"][key] = dict(mean=bm.tolist(), lo=blo.tolist(), hi=bhi.tolist())
    res["band_width_share"] = [float(b.mean()) for b in bands(hz)]
    both = [s for s, p in per.items() if "valley" in p and "polish" in p]
    if both:
        V = np.stack([per[s]["valley"] for s in both])
        Q = np.stack([per[s]["polish"] for s in both])
        rng, bs = np.random.default_rng(1), []
        f = lambda A: np.array([A[:, b].sum() for b in bands(hz)]) / A.sum()  # noqa: E731
        for _ in range(2000):
            i = rng.integers(0, len(both), len(both))
            bs.append(f(V[i]) - f(Q[i]))
        res["valley_minus_polish_band_share"] = dict(n=len(both), mean=(f(V) - f(Q)).tolist(),
                                                     lo=np.percentile(bs, 2.5, 0).tolist(),
                                                     hi=np.percentile(bs, 97.5, 0).tolist())
    open(out, "w").write(json.dumps(res, indent=1))
    for k, v in res["bands"].items():
        print(k, res["profiles"][k]["n"], " ".join(f"{m:.2f}[{a:.2f},{b:.2f}]" for m, a, b in zip(v["mean"], v["lo"],
                                                                                                   v["hi"])))
    if both:
        v = res["valley_minus_polish_band_share"]
        print("valley-polish", v["n"], " ".join(f"{m:+.3f}[{a:+.3f},{b:+.3f}]" for m, a, b in zip(v["mean"], v["lo"],
                                                                                                    v["hi"])))


if __name__ == "__main__":
    main(sys.argv[1])
