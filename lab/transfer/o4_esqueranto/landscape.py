"""Landscape diagnostic: many independent cold Adam chains per instance, run to convergence.

    .venv-o4/bin/python -m lab.transfer.o4_esqueranto.landscape --family gkp --count 8 \
        --modes 3 --cutoff 24 --displaced --chains 40 --steps 4000 --out <diag.json>

Per instance: every chain's best penalised loss, fidelity and herald probability; the best
found; the cold-start probability p that a single chain ends within the lock tolerance of
the best found (`lock_threshold`); a log10-loss histogram. The campaign gate (protocol):
proceed only if p <= ~0.3 on most instances.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time

import numpy as np

from .instances import ARCHIVE_SEED0, TEST_SEED0, family_specs, pattern_of, target_state, test_specs
from .objective import Template, use_float64
from .optimize import Engine, Tracker

TOL_REL, TOL_ABS = 0.1, 1e-4


def lock_threshold(best_loss: float) -> float:
    """Lock = penalised loss within 10 % (relative) + 1e-4 (absolute) of the best known."""
    return (1.0 + TOL_REL) * best_loss + TOL_ABS


def template_from(a) -> Template:
    return Template(modes=a.modes, cutoff=a.cutoff, displaced=a.displaced, lam=a.lam, p_min=a.p_min,
                    leak_w=a.leak_w)


def add_template_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--modes", type=int, default=3)
    p.add_argument("--cutoff", type=int, default=24)
    p.add_argument("--displaced", action="store_true")
    p.add_argument("--lam", type=float, default=0.01)
    p.add_argument("--p-min", type=float, default=1e-4)
    p.add_argument("--leak-w", type=float, default=10.0)


def chains_to_convergence(tpl: Template, spec: str, chains: int, steps: int, seed: int, lr: float = 0.03):
    """Run `chains` independent cold chains for `steps` Adam steps each; per-chain summaries."""
    pattern = pattern_of(spec)
    eng = Engine(tpl, pattern, target_state(tpl, spec), lr=lr)
    tr = Tracker(budget=chains * steps)
    x0 = tpl.random(np.random.default_rng(seed), chains)
    x, _, best = eng.adam(x0, steps, tr)
    # Re-evaluate each chain at its final point (best per chain is tracked as loss only).
    loss_end, fid_end, prob_end = eng.value(x)
    return {"best_loss": best.tolist(), "end_loss": loss_end.tolist(), "end_fidelity": fid_end.tolist(),
            "end_prob": prob_end.tolist(), "wall_s": tr.finish(), "compile_s": eng.compile_s,
            "best_x": tr.best_x.tolist()}


def summarise(best: np.ndarray) -> dict:
    b = float(np.min(best))
    th = lock_threshold(b)
    edges = np.arange(-8, 0.5, 0.5)
    hist, _ = np.histogram(np.log10(np.maximum(best, 1e-8)), bins=edges)
    return {"best": b, "threshold": th, "p": float(np.mean(best <= th)),
            "quantiles": dict(zip(("q10", "q50", "q90"), np.quantile(best, [0.1, 0.5, 0.9]).tolist())),
            "hist_log10_edges": edges.tolist(), "hist": hist.tolist()}


def dump(a, tpl: Template, rows: list[dict]) -> dict:
    ps = np.array([r["p"] for r in rows])
    keep = ("modes", "cutoff", "displaced", "r_max", "amp_max", "efficiency", "p_min", "lam", "leak_max", "leak_w")
    out = {"template": {k: getattr(tpl, k) for k in keep}, "family": a.family, "chains": a.chains,
           "steps": a.steps, "tolerance": {"rel": TOL_REL, "abs": TOL_ABS}, "instances": rows,
           "p_median": float(np.median(ps)), "frac_p_le_0.3": float(np.mean(ps <= 0.3))}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out + ".tmp", "w") as f:
        json.dump(out, f)
    os.replace(a.out + ".tmp", a.out)
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--family", required=True, help="cat | gkp | on | mix | test (campaign test specs)")
    p.add_argument("--count", type=int, default=8)
    p.add_argument("--seed0", type=int, default=ARCHIVE_SEED0)
    p.add_argument("--start", type=int, default=0, help="first spec index (shards of the list)")
    p.add_argument("--shard-size", type=int, default=None)
    p.add_argument("--chains", type=int, default=40)
    p.add_argument("--steps", type=int, default=4000)
    p.add_argument("--out", required=True)
    add_template_args(p)
    a = p.parse_args(argv)
    use_float64()
    tpl = template_from(a)
    rows = json.load(open(a.out))["instances"] if os.path.exists(a.out) else []
    have = {r["spec"] for r in rows}
    # family "test": the campaign's test instances (stage-A references), chain seeds from TEST_SEED0
    if a.family == "test":
        specs, a.seed0 = test_specs(a.count), TEST_SEED0
    else:
        specs = family_specs(a.family, a.count, a.seed0)
    stop = len(specs) if a.shard_size is None else min(len(specs), a.start + a.shard_size)
    for i in range(a.start, stop):
        spec = specs[i]
        if spec in have:
            continue
        t = time.time()
        r = chains_to_convergence(tpl, spec, a.chains, a.steps, seed=5_000_000 + a.seed0 + i)
        r.update(summarise(np.asarray(r["best_loss"])), spec=spec)
        rows.append(r)
        dump(a, tpl, rows)  # after every instance: resumable, partial runs keep their evidence
        k = int(np.argmin(r["best_loss"]))
        print(f"{spec}: best {r['best']:.2e} p={r['p']:.2f} q50={r['quantiles']['q50']:.2e} "
              f"F_end={r['end_fidelity'][k]:.5f} P_end={r['end_prob'][k]:.1e} {time.time() - t:.0f}s", flush=True)
    out = dump(a, tpl, rows)
    print(f"median p {out['p_median']:.2f}; fraction with p <= 0.3: {out['frac_p_le_0.3']:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
