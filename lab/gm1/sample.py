"""GM1 starts for the offline check: per target, lib-v5 transplants (S2fT's positional transplant, every entry outside
the excluded orbits) and model samples at the same count, written as one .npz per target for gm_sweep.py.

Arms (n = number of library transplants on that target, so every arm has the same count):
  lib      transplants of lib-v5 entries outside the target's orbit and outside every --exclude orbit
  gm       model samples at loss condition --q, guidance 1, decoded as sampled
  gmsnap   the same samples with every lock written exactly at the bound (encoding.decode lock_snap)
  gmw2     fresh samples at --q with classifier-free guidance 2, lock_snap
Also writes a JSON summary per target: lock fractions and distinctness of the starts (sample.stats).

    .venv/bin/python lab/gm1/sample.py --model M.pkl --cases fresh3 --out-dir .../starts-xf3
"""
import argparse, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import encoding as E  # noqa: E402
import model as M  # noqa: E402
from data import F2, HOLDOUTS, LIB, case_orbits  # noqa: E402

import s2ft_base as B  # noqa: E402  (fused2 on sys.path via encoding)


def target_keys(seed):
    from dfbench.problems import UIFOProblem
    p = UIFOProblem(size=3, topology_seed=seed)
    return [B.pair_key(q) for q in p.optimization_pairs], p.topology_string


def lib_starts(keys, target, exclude):
    lb, ub = E.bounds(keys)
    orbit = B.own_orbit(target) | exclude
    lib = json.loads(LIB.read_text())["entries"]
    return np.array([B.transplant(e["kv"], keys, lb, ub) for e in lib if e["topology"] not in orbit])


def lock_frac(X, keys):
    ti = np.array([E.prop_of(k) == "tuning" for k in keys])
    t = X[:, ti]
    return float(np.mean(np.abs(((t + 90.0) % 180.0) - 90.0) < E.LOCK_DEG)), float(np.mean(360.0 - np.abs(t) < E.LOCK_DEG))


def stats(arms, keys):
    """Per arm: lock fraction (any k*180, and at the bound), distinct lock patterns, median nearest-neighbour distance
    in the encoded chart (within the arm, and to the closest library transplant)."""
    enc = {a: np.stack([E.encode(x, keys)[:, 1] for x in X]) for a, X in arms.items()}
    ti = np.array([E.prop_of(k) == "tuning" for k in keys])
    out = {}
    for a, X in arms.items():
        m = min(len(X), 512)
        d_in = np.linalg.norm(enc[a][:m, None] - enc[a][None, :m], axis=-1) / np.sqrt(len(keys))
        np.fill_diagonal(d_in, np.inf)
        d_lib = np.linalg.norm(enc[a][:m, None] - enc["lib"][None], axis=-1) / np.sqrt(len(keys))
        if a == "lib":
            d_lib = d_in
        pat = {tuple(np.round(360.0 - np.abs(x[ti]) < E.LOCK_DEG)) for x in X}
        lf, lb_ = lock_frac(X, keys)
        out[a] = dict(n=len(X), lock_frac=round(lf, 3), lock_at_bound=round(lb_, 3), lock_patterns=len(pat),
                      nn_within_med=round(float(np.median(d_in.min(1))), 4),
                      nn_lib_med=round(float(np.median(d_lib.min(1))), 4))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True); ap.add_argument("--cases", choices=("fresh3",), required=True)
    ap.add_argument("--out-dir", required=True); ap.add_argument("--q", type=float, default=-0.8)
    ap.add_argument("--seed", type=int, default=20261129); ap.add_argument("--flow-steps", type=int, default=32)
    ap.add_argument("--only", default="", help="comma list of cases (seeds stay tied to the case index)")
    a = ap.parse_args()
    p, meta = M.load(a.model)
    tmax = meta["tmax"]
    cases = json.loads(Path(HOLDOUTS[a.cases]).read_text())["cases"]
    exclude = case_orbits(HOLDOUTS[a.cases])
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    summary = {}
    for j, c in enumerate(cases):
        if a.only and c["case"] not in a.only.split(","):
            continue
        if (out / f"{c['case']}.json").exists():
            continue
        keys, target = target_keys(c["topology_seed"])
        assert target == c["topology"], c
        arms = dict(lib=lib_starts(keys, target, exclude))
        n = len(arms["lib"])
        f = np.zeros((tmax, len(E.FEATURES)), np.int32)
        m = np.zeros(tmax, bool)
        f[:len(keys)], m[:len(keys)] = E.features(keys, target), True
        ch = M.sample(p, f, m, n, a.q, w=1.0, steps=a.flow_steps, seed=a.seed + j)[:, :len(keys)]
        arms["gm"] = np.stack([E.decode(c_, keys) for c_ in ch])
        arms["gmsnap"] = np.stack([E.decode(c_, keys, lock_snap=True) for c_ in ch])
        ch2 = M.sample(p, f, m, n, a.q, w=2.0, steps=a.flow_steps, seed=a.seed + 1000 + j)[:, :len(keys)]
        arms["gmw2"] = np.stack([E.decode(c_, keys, lock_snap=True) for c_ in ch2])
        np.savez_compressed(out / f"{c['case']}.npz", keys=np.array(keys), target=np.array(target),
                            **{f"arm_{k}": v for k, v in arms.items()})
        summary[c["case"]] = dict(topology_seed=c["topology_seed"], target=target, n=n, **stats(arms, keys))
        (out / f"{c['case']}.json").write_text(json.dumps(summary[c["case"]]))
        print(c["case"], json.dumps(summary[c["case"]]), flush=True)
    summary = {c["case"]: json.loads((out / f"{c['case']}.json").read_text()) for c in cases
               if (out / f"{c['case']}.json").exists()}
    (out / "summary.json").write_text(json.dumps(dict(model=a.model, model_meta={k: v for k, v in meta.items() if k != "hist"},
                                                      q=a.q, seed=a.seed, cases=summary), indent=1))


if __name__ == "__main__":
    main()
