"""DX1: evaluate constructive (template.py) starts on one topology and write the best as donors for opt.py.
    PYTHONPATH=<dff>/src python lab/dx1/tstarts.py --topology-seed S --variants 64 --out starts.jsonl [--keep 32]"""
import argparse, json, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from template import build_x, roles, templates  # noqa: E402

GRID = np.linspace(-90.0, 90.0, 721)[:-1]


def lock(f, x, idx, t):
    """Sequential tuning scans: each ETM and the PRM to maximum hard-side power (cavity resonance), then the BS and
    SRM tunings to minimum sensitivity loss. Coarse 0.25-deg grid, then a 0.002-deg refine around the best."""
    rl = roles(t)
    steps = [(m, "power") for m in rl["etm"] + [rl["prm"]]] + [(rl["bs"], "loss"), (rl["srm"], "loss")]
    for name, goal in steps:
        k = idx.get((name, "tuning"))
        if k is None:
            continue
        for grid in (GRID, None):
            g = grid if grid is not None else x[k] + np.linspace(-0.25, 0.25, 251)
            X = np.repeat(x[None], len(g), 0)
            X[:, k] = g
            _, aux = f(X)
            if goal == "power":
                score = -np.asarray(aux["power_values"]["hard"]).reshape(len(g), -1).max(1)
            else:
                score = np.asarray(aux["sensitivity_loss"])
            score = np.where(np.isfinite(score), score, np.inf)
            x = X[int(np.argmin(score))].copy()
    return x


def lighten(x, idx, t, rng, mode):
    """LM1: put light masses on the template's own mirrors before locking (heavy: unchanged)."""
    if mode != "light":
        return x
    from template import MIR, neighbour_mirror
    r, c = t["center"]
    names = [f"{MIR[a]}{r}{c}" for a in t["arms"]] + [neighbour_mirror(t["center"], a) for a in t["arms"]]
    names += [f"{MIR[t['inp']]}{r}{c}", f"{MIR[t['out']]}{r}{c}", f"center{r}{c}"]
    ks = [idx[(n + "sus", "mass")] for n in names if (n + "sus", "mass") in idx]
    pick = rng.random(len(ks)) < 0.5
    if ks and not pick.any():
        pick[rng.integers(len(ks))] = True
    x = x.copy()
    for k, on in zip(ks, pick):
        if on:
            x[k] = 10 ** rng.uniform(-2.0, 0.0)
    return x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topology-seed", type=int, required=True)
    ap.add_argument("--variants", type=int, default=64)
    ap.add_argument("--keep", type=int, default=32)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mass", default="heavy", choices=["heavy", "light"],
                    help="light: each Michelson mirror (ETMs, ITMs, PRM, SRM, BS) is 0.01-1 kg with p = 0.5 before "
                         "locking, at least one; rows are kept in draw order, not by start loss (LM1)")
    a = ap.parse_args()
    import jax
    jax.config.update("jax_enable_x64", True)
    import differometor_fast as dff
    p = dff.make_fast_problem(a.topology_seed)
    lb, ub = np.asarray(p.bounds)
    ts = templates(p.topology_string)
    rng = np.random.default_rng([a.seed, a.topology_seed])
    f = jax.jit(jax.vmap(p.objective_function_aux))
    rows = []
    for k, t in enumerate(ts):
        idx = {(str(q[0]), str(q[-1])): i for i, q in enumerate(p.optimization_pairs)}
        X = np.stack([lock(f, lighten(build_x(t, p.optimization_pairs, lb, ub, rng), idx, t, rng, a.mass), idx, t)
                      for _ in range(a.variants)])
        _, aux = f(X)
        s, fe = np.asarray(aux["sensitivity_loss"]), np.asarray(aux["is_feasible"])
        print(k, t["center"], t["inp"], t["laser"], t["read"], "plain" if t["plain_path"] else "circ",
              "best", round(float(s.min()), 3), "best feasible", round(float(np.where(fe, s, 9).min()), 3),
              "median", round(float(np.median(s)), 3), flush=True)
        hard = np.asarray(aux["power_values"]["hard"]).reshape(len(X), -1)
        per = -(-a.keep // max(len(ts), 1))
        for j in (range(min(per, len(s))) if a.mass == "light" else np.argsort(s)[: a.keep]):
            rows.append(dict(topology_seed=a.topology_seed, best=float(s[j]), feasible=bool(fe[j]), template=k,
                             max_hard_W=float(hard[j].max()), n_hard_gt_1MW=int((hard[j] > 1e6).sum()),
                             best_bounded=X[j].tolist()))
        if a.mass == "heavy":
            rows.sort(key=lambda r: r["best"])
        Path(a.out).write_text("".join(json.dumps(r) + "\n" for r in rows[: a.keep]))  # after every template
    if a.mass == "heavy":
        rows.sort(key=lambda r: r["best"])
    Path(a.out).write_text("".join(json.dumps(r) + "\n" for r in rows[: a.keep]))


if __name__ == "__main__":
    main()
