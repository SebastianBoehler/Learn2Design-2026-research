"""FL1 fidelity check (docs/research/2026-11-28-fl1-protocol.md): do 5/10/25-frequency grids track the 50-frequency
merit where the final phase works, i.e. on deep, locked designs? HX3 check C covered transplants and shallow descents.

    .venv/bin/python lab/fl1/fidelity.py rows             # local: endpoint rows per R3 development topology
    python fidelity.py run --rows rows-T.json --out r.json  # cluster (cwd fused2, PYTHONPATH as the evaluator)

Rows: set E = distinct harness-best endpoints (best_x) of HX1/HX3/HX4 runs on the topology (up to 192, seeded
subset), depth spread from shallow to the deepest we have. Set P = the deepest endpoint and 63 perturbations of it in
the sigmoid chart, z + 0.1 N(0, 1) (rep2-long's refresh move): the final phase's neighbourhood question.
Per set and grid: Spearman with the 50-frequency merit on rows feasible at 50, top-8-in-16 recall, the full-merit rank
of the grid's argmin, median cosine between grid and full gradients (feasible rows), mean merit offset.
"""
import argparse, json, sys, time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
F2 = ROOT / ".journal/day-review-20261011/fused2"
OUT = F2 / "data/fl1-20261128/fid"
TOPOS = (650941223, 1363760596, 239637960, 1211049875)  # R3 development cases with most deep endpoints
SOURCES = ("hx1-20261126", "hx3-20261128", "hx4-20261128")
GRIDS = (5, 10, 25, 50)


def rows():
    OUT.mkdir(parents=True, exist_ok=True)
    for T in TOPOS:
        keys, X, src, seen = None, [], [], set()
        for s in SOURCES:
            for p in sorted((F2 / "data" / s / "raw").glob("**/*.json")):
                try:
                    r = json.loads(p.read_text())
                except (ValueError, OSError):
                    continue
                if not isinstance(r, dict) or r.get("topology_seed") != T or r.get("best_x") is None:
                    continue
                if keys is None:
                    keys = r["keys"]
                if r["keys"] != keys:
                    continue
                k = np.round(np.asarray(r["best_x"], float), 4).tobytes()
                if k in seen:
                    continue
                seen.add(k)
                X.append(r["best_x"])
                src.append([str(p.relative_to(F2)), r["best"]])
        pick = np.random.default_rng([20261128, T]).permutation(len(X))[:192]
        rec = dict(topology_seed=T, keys=keys, X=[X[i] for i in pick], source=[src[i] for i in pick], n_all=len(X))
        (OUT / f"rows-{T}.json").write_text(json.dumps(rec))
        print(T, len(X), "endpoints,", len(pick), "kept; deepest", min(b for _, b in rec["source"]))


def spearman(a, b):
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1]) if len(a) > 2 else None


def compare(M, G, offset=1000.0):
    full, gf = M[50], G[50]
    feas = full < offset
    out = {}
    for nf in GRIDS[:-1]:
        lo, gl = M[nf], G[nf]
        both = feas & (lo < offset)
        fo = np.argsort(np.where(feas, full, np.inf))
        lo_f = np.where(feas, lo, np.inf)
        cos = np.sum(gl * gf, 1) / (np.linalg.norm(gl, axis=1) * np.linalg.norm(gf, axis=1) + 1e-30)
        out[str(nf)] = dict(n_feasible=int(feas.sum()), feas_agree=float(np.mean(feas == (lo < offset))),
                            spearman=spearman(full[feas], lo[feas]) if feas.sum() > 2 else None,
                            top8_in_16=len(set(fo[:8]) & set(np.argsort(lo_f)[:16])) / 8 if feas.sum() >= 16 else None,
                            argmin_full_rank=int(np.flatnonzero(fo == int(np.argmin(lo_f)))[0]),
                            grad_cos_median=float(np.median(cos[feas])) if feas.any() else None,
                            grad_cos_q10=float(np.quantile(cos[feas], 0.1)) if feas.any() else None,
                            mean_offset=float(np.mean(lo[both] - full[both])) if both.any() else None)
    return out


def run():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd"); ap.add_argument("--rows", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    import jax
    jax.config.update("jax_enable_x64", True)
    import differometor_fast as dff
    import s2ft_base as B
    from skeleton_moves import make_grad_eval
    rec = json.loads(Path(a.rows).read_text())
    T = rec["topology_seed"]
    res = dict(schema="learn2design.fl1.fidelity.v1", topology_seed=T, devices=[str(d) for d in jax.devices()],
               build_s={}, first_call_s={})
    ev = {}
    for nf in GRIDS:
        t = time.time()
        kw = {} if nf == 50 else dict(allow_unverified=True, problem_kwargs=dict(n_frequencies=nf))
        o = dff.make_fast_objective(T, kind="root", max_time=1e9, **kw)
        if nf == 50:
            keys, bounds = [B.pair_key(p) for p in o.optimization_pairs], np.asarray(o.bounds, dtype=np.float64)
        ev[nf] = make_grad_eval(o._problem, np.asarray(o.bounds, dtype=np.float64), 64)
        res["build_s"][str(nf)] = round(time.time() - t, 2)
    assert keys == rec["keys"], "row keys differ from the objective's"
    lb, ub = bounds
    X = np.clip(np.asarray(rec["X"], float), lb + 1e-9 * (ub - lb), ub - 1e-9 * (ub - lb))
    ZE = np.log((X - lb) / (ub - X))
    deep = int(np.argmin([b for _, b in rec["source"]]))
    rng = np.random.default_rng([20261128, T])
    ZP = np.vstack([ZE[deep], ZE[deep] + 0.1 * rng.standard_normal((63, ZE.shape[1]))])
    for nf in GRIDS:
        t = time.time()
        ev[nf](ZE[:64])
        res["first_call_s"][str(nf)] = round(time.time() - t, 2)
    sets = {}
    for name, Z in (("E", ZE), ("P", ZP)):
        M, G = {}, {}
        for nf in GRIDS:
            M[nf], G[nf] = ev[nf](Z)
        sets[name] = dict(n=len(Z), full_min=float(np.min(M[50])), full_median=float(np.median(M[50])),
                          compare=compare(M, G), merits={str(k): v.tolist() for k, v in M.items()})
    res.update(sets=sets, recorded_best=[b for _, b in rec["source"]], n_all=rec["n_all"])
    Path(a.out).write_text(json.dumps(res))
    print(json.dumps({k: {nf: (c["spearman"], c["grad_cos_median"]) for nf, c in v["compare"].items()}
                      for k, v in sets.items()}), file=sys.stderr)


if __name__ == "__main__":
    rows() if sys.argv[1:2] == ["rows"] else run()
