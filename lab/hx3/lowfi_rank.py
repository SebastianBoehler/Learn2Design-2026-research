"""HX3 check C: does the low-fidelity grid rank designs like the 50-frequency merit, and what does a row cost?

    python lowfi_rank.py --topology-seed T --n 192 --snaps 0,50,200 --out r.json   (cwd: fused2)
Designs: n library transplants (target orbit excluded, as ctx.library) and the same rows after 50 and 200 full-
fidelity Adam steps (tunings damped as steered-r14), so ranks span unlocked, shallow and deep states. Every snapshot
is scored at nfreq 5, 10, 25 and 50. Cost: median seconds per 64-row merit+gradient call per grid after compile.
"""
import argparse, json, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jaxcache import enable, finish  # noqa: E402

GRIDS = (5, 10, 25, 50)


def ranks(a):
    r = np.empty(len(a))
    r[np.argsort(a, kind="stable")] = np.arange(len(a))
    return r


def spearman(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3:
        return None
    ra, rb = ranks(a), ranks(b)
    return float(np.corrcoef(ra, rb)[0, 1])


def topk_recall(full, low, k, m):
    """Fraction of the full-fidelity top-k that survives in the low-fi top-m (a halving race's question)."""
    if len(full) < m:
        return None
    return len(set(np.argsort(full)[:k]) & set(np.argsort(low)[:m])) / k


def compare(merits, offset=1000.0):
    """Per low-fi grid vs full: Spearman on rows feasible at full, feasibility agreement, top-16-in-32 recall."""
    full = merits[50]
    feas = full < offset
    out = {}
    for nf in GRIDS[:-1]:
        lo = merits[nf]
        both = feas & (lo < offset)
        out[str(nf)] = dict(n_feasible_full=int(feas.sum()), n_feasible_both=int(both.sum()),
                            feas_agree=float(np.mean(feas == (lo < offset))),
                            spearman_feasible=spearman(full[feas], lo[feas]),
                            spearman_all=spearman(full, lo),
                            top16_in_32=topk_recall(np.where(feas, full, np.inf)[feas], lo[feas], 16, 32),
                            mean_diff=float(np.mean(lo[both] - full[both])) if both.any() else None)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topology-seed", type=int, required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=192); ap.add_argument("--snaps", default="0,50,200")
    ap.add_argument("--library", default="assets/lib-v4.json"); ap.add_argument("--chunk", type=int, default=64)
    ap.add_argument("--timing-calls", type=int, default=20); ap.add_argument("--cache-root", default="")
    a = ap.parse_args()
    import jax
    jax.config.update("jax_enable_x64", True)
    import differometor_fast as dff
    import s2ft_base as B
    from skeleton_moves import kind, make_grad_eval
    cache = enable(a.cache_root, [Path(dff.__file__).parent, Path(B.__file__)], jax.devices()[0].device_kind)
    res = dict(schema="learn2design.hx3.lowfi_rank.v1", topology_seed=a.topology_seed, n=a.n,
               devices=[str(d) for d in jax.devices()], build_s={}, first_call_s={}, call_s={})
    ev = {}
    for nf in GRIDS:
        t = time.time()
        kw = {} if nf == 50 else dict(allow_unverified=True, problem_kwargs=dict(n_frequencies=nf))
        o = dff.make_fast_objective(a.topology_seed, kind="root", max_time=1e9, **kw)
        if nf == 50:
            keys = [B.pair_key(p) for p in o.optimization_pairs]
            bounds = np.asarray(o.bounds, dtype=np.float64)
            target = o._problem.topology_string
        ev[nf] = make_grad_eval(o._problem, np.asarray(o.bounds, dtype=np.float64), a.chunk)
        res["build_s"][str(nf)] = round(time.time() - t, 2)
    lb, ub = bounds
    lib = [e for e in B.load_library(a.library) if e["topology"] not in B.own_orbit(target)]
    rng = np.random.default_rng([20261127, a.topology_seed])
    pick = rng.choice(len(lib), size=min(a.n, len(lib)), replace=False)
    X = np.array([B.transplant(lib[i]["kv"], keys, lb, ub) for i in pick])
    span = ub - lb
    X = np.clip(X, lb + 1e-6 * span, ub - 1e-6 * span)
    Z = np.clip(np.log((X - lb) / (ub - X)), -14, 14)
    for nf in GRIDS:  # first call = compile (cache state recorded)
        t = time.time()
        ev[nf](Z[:a.chunk])
        res["first_call_s"][str(nf)] = round(time.time() - t, 2)
    for nf in GRIDS:
        ts = []
        for _ in range(a.timing_calls):
            t = time.perf_counter()
            ev[nf](Z[:a.chunk])
            ts.append(time.perf_counter() - t)
        res["call_s"][str(nf)] = float(np.median(ts))
    res["rel_cost"] = {str(nf): res["call_s"][str(nf)] / res["call_s"]["50"] for nf in GRIDS[:-1]}
    tm = np.array([kind(k) == "tuning" for k in keys])
    snaps = sorted(int(s) for s in a.snaps.split(","))
    m, v, s, out = np.zeros_like(Z), np.zeros_like(Z), 0, {}
    z = Z.copy()
    for target_step in snaps:
        while s < target_step:
            s += 1
            _, g = ev[50](z)
            g = g * np.minimum(1.0, 1.0 / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12))
            m = 0.9 * m + 0.1 * g
            v = 0.999 * v + 0.001 * g * g
            d = (m / (1 - 0.9 ** s)) / (np.sqrt(v / (1 - 0.999 ** s)) + 1e-8)
            d[:, tm] *= 0.3
            z = np.clip(z - 0.1 * d, -14, 14)
        merits = {nf: ev[nf](z)[0] for nf in GRIDS}
        out[str(target_step)] = dict(compare=compare(merits), merits={str(k): v_.tolist() for k, v_ in merits.items()})
    pooled = {nf: np.concatenate([np.asarray(out[str(t)]["merits"][str(nf)]) for t in snaps]) for nf in GRIDS}
    res.update(target=target, dim=len(keys), tuning_n=int(tm.sum()), snaps=out, pooled=compare(pooled),
               cache=finish(cache))
    Path(a.out).write_text(json.dumps(res))
    print(json.dumps(dict(rel_cost=res["rel_cost"], pooled={k: v_["spearman_feasible"] for k, v_ in
                                                            res["pooled"].items()})), file=sys.stderr)


if __name__ == "__main__":
    main()
