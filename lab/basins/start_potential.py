"""Basin potential of N's start pool on one retired Round 3 case.

N screens ~1024 candidates by their *initial* loss and runs Adam from the best 16.
This measures whether that selection can see basin quality at all: from a pool
built with N's own start generator (donor transplants, then uniform random) every
start gets the same short Adam run in N's logit space; we record initial merit,
merit after each rung and the final best.

Decision use: if some starts reach far below the plateau within the burst, the
basins are reachable and selection by initial loss is the failure (successive-
halving on short bursts is the fix). If none do, the start generator itself lacks
the structure and new start families are needed.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

RUNGS = (0, 10, 25, 50, 100, 150, 200, 300, 400)


def load_engine(clean_root: Path):
    spec = importlib.util.spec_from_file_location('_n366_clean_engine', clean_root / 'submission.py')
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.ParallelAdamSubmission


def merits(loss, aux):
    loss = np.asarray(loss, float)
    m = np.where(np.asarray(aux['is_feasible'], bool), loss, 1e3 + np.asarray(aux['penalty'], float))
    return np.where(np.isfinite(m), m, np.inf)


def adam_bursts(obj, Z, steps, chunk=8, lr=0.2, lr_final=0.1, on_rung=None):
    """Same batched Adam burst from every row of Z (N's clip, betas and lr decay shape).
    Returns per-rung merits and each row's best merit."""
    t0 = time.time()
    m1 = np.zeros_like(Z); m2 = np.zeros_like(Z)
    best = np.full(len(Z), np.inf)
    history = {}
    for step in range(steps + 1):
        mer, grads = [], []
        for i in range(0, len(Z), chunk):
            loss, g, aux = obj.vmap_value_and_grad_aux(Z[i:i + chunk])
            mer.append(merits(loss, aux)); grads.append(np.asarray(g, float))
        mer, g = np.concatenate(mer), np.concatenate(grads)
        best = np.minimum(best, mer)
        if step in RUNGS or step == steps:
            history[step] = dict(merit=mer.tolist(), best=best.tolist(), seconds=time.time() - t0)
            if on_rung is not None:
                on_rung(history)
        if step == steps:
            break
        g = np.where(np.isfinite(g), g, 0.0)
        g *= np.minimum(1.0, 1.0 / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12))  # N's grad clip
        m1 = 0.9 * m1 + 0.1 * g; m2 = 0.99 * m2 + 0.01 * g * g
        rate = lr * (lr_final + (1 - lr_final) * (1 - step / steps))  # N's linear decay shape
        Z = Z - rate * (m1 / (1 - 0.9 ** (step + 1))) / (np.sqrt(m2 / (1 - 0.99 ** (step + 1))) + 1e-8)
    return history, best


def run(clean_root, case, pool, steps, out, chunk=8, lr=0.2, lr_final=0.1):
    import jax
    import jax.numpy as jnp
    from dfbench import Objective
    from dfbench.problems import UIFOProblem
    from lab.r3_replay.seeds import R3_SEEDS
    topology_seed, optimizer_seed = R3_SEEDS[case]
    obj = Objective(UIFOProblem(size=3, topology_seed=topology_seed), max_time=4 * 3600, verbose=0,
                    save=['is_feasible', 'batched_loss', 'batched_is_feasible'])
    Engine = load_engine(clean_root)
    engine = Engine(n_chains=pool)  # same donor settings as N (96 transplants, loss weight 0.5)
    engine.prepare(obj, unbounded=True, random_seed=optimizer_seed)
    key = jax.random.PRNGKey(optimizer_seed)
    ws = engine._load_index(obj)
    starts = engine._build_starts(obj, key, ws)  # bounded (pool, n): donors first, then random
    donor_lines = [s for s in engine.phase_log if s.startswith('donor ')][:pool]
    lb, ub = (np.asarray(b, float) for b in obj.bounds)

    def tight_inv(u):
        u = jnp.clip(u, 1e-12, 1.0 - 1e-12)
        return jnp.log(u / (1.0 - u))

    obj.set_space_mode(True, unit_mapping=jax.nn.sigmoid, inverse_unit_mapping=tight_inv)
    Z = np.asarray(tight_inv((starts - lb) / (ub - lb)), float)
    obj.start_logging()
    t0 = time.time()

    def save(history):
        out.write_text(json.dumps(dict(case=case + 1, pool=pool, steps=steps, n_donors=len(donor_lines),
                                       donors=donor_lines, history=history), indent=1))

    history, best = adam_bursts(obj, Z, steps, chunk, lr, lr_final, on_rung=save)
    init, final = np.asarray(history[0]['merit']), best
    ok = np.isfinite(init) & np.isfinite(final) & (init < 1e3) & (final < 1e3)
    rank_corr = float(np.corrcoef(np.argsort(np.argsort(init[ok])), np.argsort(np.argsort(final[ok])))[0, 1]) if ok.sum() > 3 else None
    summary = dict(case=case + 1, pool=pool, steps=steps, seconds=time.time() - t0, n_donors=len(donor_lines),
                   final_best=float(final.min()), final_quantiles=np.quantile(final[np.isfinite(final)], [0, .05, .25, .5]).tolist(),
                   best_donor=float(final[:len(donor_lines)].min()) if donor_lines else None,
                   best_random=float(final[len(donor_lines):].min()) if len(donor_lines) < pool else None,
                   initial_vs_final_rank_corr=rank_corr,
                   top16_by_initial_final_best=float(final[np.argsort(init)[:16]].min()),
                   donors=donor_lines, history=history)
    out.write_text(json.dumps(summary, indent=1))
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--clean', type=Path, required=True)
    parser.add_argument('--case', type=int, required=True)
    parser.add_argument('--pool', type=int, default=128)
    parser.add_argument('--steps', type=int, default=200)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    from jax import config
    config.update('jax_enable_x64', True)
    r = run(args.clean.resolve(), args.case, args.pool, args.steps, args.out)
    print(json.dumps({k: r[k] for k in ('case', 'final_best', 'final_quantiles', 'best_donor', 'best_random',
                                        'initial_vs_final_rank_corr', 'top16_by_initial_final_best')}))


if __name__ == '__main__':
    main()
