"""ST1 diagnostics (CPU, float64, reference differometor): loss and power structure of designs at the OFFICIAL limits.

Per design: official loss (sensitivity + penalty; equals the sensitivity loss when feasible), feasibility, per-component
hard-side carrier power, count at the hard limit (>= 0.99 x 3.5 MW) and above 1 MW, soft-side count at its limit
(>= 0.99 x 2 kW), tuning lock fraction (mirror/beamsplitter tunings within 0.01 deg of a multiple of 180 deg), and
PF0's carrier trace (legs with both end mirrors > 3 MW, series pairs on a directional beamsplitter). Built on
fused2/r4_power.py (prune.power_report) and fused2/pf0_power_census.py (tracer).

    .venv/bin/python lab/st1/diagnose.py IN.jsonl [IN2.jsonl ...] > OUT.jsonl
IN rows: {label, case, topology_seed, x | best_bounded}; label defaults to the file stem.
"""
import contextlib, json, sys
from pathlib import Path

import numpy as np

F2 = Path(__file__).resolve().parents[2] / ".journal/day-review-20261011/fused2"
sys.path.append(str(F2))
HARD, SOFT = 3.5e6, 2e3
LOCK_DEG = 0.01


def lock_fraction(keys, x):
    ti = [i for i, k in enumerate(keys) if "'tuning'" in k]
    if not ti:
        return None
    t = np.asarray(x, float)[ti]
    return float(np.mean(np.abs(((t + 90.0) % 180.0) - 90.0) < LOCK_DEG))


def diagnose(problem, tracer, keys, x):
    import jax.numpy as jnp
    from prune import power_report
    x = np.asarray(x, float)
    loss, aux = problem.objective_function_aux(jnp.asarray(x))
    rep = power_report(problem, x)
    hard = sorted(((v[0], c) for c, v in rep.items()), reverse=True)
    soft = [v[1] for v in rep.values()]
    tr = tracer(x)
    return dict(loss=float(loss), feasible=bool(aux["is_feasible"]), penalty=float(aux["penalty"]),
                sensitivity_loss=float(aux["sensitivity_loss"]),
                max_hard_MW=hard[0][0] / 1e6, n_hard_at_limit=sum(v >= 0.99 * HARD for v, _ in hard),
                n_gt_1MW=sum(v > 1e6 for v, _ in hard), n_soft_at_limit=sum(v >= 0.99 * SOFT for v in soft),
                hard_MW=[[c, round(v / 1e6, 4)] for v, c in hard if v > 1e5],
                lock_frac=lock_fraction(keys, x), legs_gt3MW=tr["n3"], legs_gt1MW=tr["n1"], series3=tr["series3"],
                top_legs=tr["top_legs"], top_leg_MW=tr["top_mw"])


def rows(paths):
    for p in paths:
        for line in Path(p).read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                r.setdefault("label", Path(p).stem)
                yield r


def main(paths):
    import jax
    jax.config.update("jax_enable_x64", True)
    from dfbench.problems import UIFOProblem
    from pf0_power_census import tracer as make_tracer
    from s2ft_base import pair_key
    cache = {}
    for r in rows(paths):
        t = int(r["topology_seed"])
        if t not in cache:
            with contextlib.redirect_stdout(sys.stderr):  # UIFOProblem prints its seed
                p = UIFOProblem(size=3, topology_seed=t)
            cache[t] = (p, make_tracer(p), [pair_key(q) for q in p.optimization_pairs])
        p, tr, keys = cache[t]
        x = r.get("x") or r.get("best_bounded")
        out = dict(label=r["label"], case=r.get("case"), topology_seed=t, reported=r.get("best"))
        out.update(diagnose(p, tr, keys, x) if x is not None else dict(error="no design"))
        print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
