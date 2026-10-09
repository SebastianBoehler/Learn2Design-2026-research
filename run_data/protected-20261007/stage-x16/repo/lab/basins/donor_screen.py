"""Donors by quality instead of topology distance, on one retired Round 3 case.

N transplants its 96 Hamming-nearest donors, but they sit 7-9 of 22 characters
away: effectively unrelated topologies. This transplants the `top` best corpus
designs (one per size-3 topology, ranked by corpus loss) with N's own transplant
code, screens all of them by initial merit (value only), and gives the best `pool`
the same Adam burst as lab.basins.start_potential. Compare with that probe's
N-pool result on the same case.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

from .start_potential import adam_bursts, load_engine, merits


def screen(obj, Z, chunk):
    out, i = [], 0
    while i < len(Z):
        try:
            loss, aux = obj.vmap_value_aux(Z[i:i + chunk])
        except Exception as error:  # XLA out of memory: smaller value-only batches
            if 'RESOURCE_EXHAUSTED' not in repr(error) or chunk == 1:
                raise
            chunk //= 2
            continue
        out.append(merits(loss, aux)); i += chunk
    return np.concatenate(out), chunk


def run(clean_root, case, top, pool, steps, out, chunk=16):
    import sys
    import jax
    import jax.numpy as jnp
    from dfbench import Objective
    from dfbench.problems import UIFOProblem
    from lab.r3_replay.seeds import R3_SEEDS
    topology_seed, optimizer_seed = R3_SEEDS[case]
    obj = Objective(UIFOProblem(size=3, topology_seed=topology_seed), max_time=4 * 3600, verbose=0,
                    save=['is_feasible', 'batched_loss', 'batched_is_feasible'])
    Engine = load_engine(clean_root)
    module = sys.modules[Engine.__module__]
    engine = Engine(n_chains=pool)
    engine.prepare(obj, unbounded=True, random_seed=optimizer_seed)
    ws = engine._load_index(obj)
    ctx = module._public_context(obj)
    target = np.array(list(ctx.topology_string))
    t0 = time.time()
    cands = [j for j in np.argsort(ws.best_losses) if len(ws.topo_list[j]) == len(target)][:top]
    rows, starts = [], []
    for j in cands:
        topo = ws.topo_list[j]
        try:
            starts.append(ws.transplant(ctx, topo, int(ws.best_entry_idx[j])))
        except Exception:
            continue
        rows.append(dict(topo=topo, corpus_loss=float(ws.best_losses[j]),
                         dist=int((np.array(list(topo)) != target).sum()), fill=float(ws.last_fill_ratio)))
    transplant_seconds = time.time() - t0
    lb, ub = (np.asarray(b, float) for b in obj.bounds)

    def tight_inv(u):
        u = jnp.clip(u, 1e-12, 1.0 - 1e-12)
        return jnp.log(u / (1.0 - u))

    obj.set_space_mode(True, unit_mapping=jax.nn.sigmoid, inverse_unit_mapping=tight_inv)
    Z = np.asarray(tight_inv((np.asarray(starts) - lb) / (ub - lb)), float)
    obj.start_logging()
    t1 = time.time()
    init, used_chunk = screen(obj, Z, chunk)
    screen_seconds = time.time() - t1
    for r, m in zip(rows, init):
        r['initial'] = float(m)
    order = np.argsort(init)[:pool]
    result = dict(case=case + 1, top=top, pool=pool, steps=steps, screened=len(rows),
                  transplant_seconds=transplant_seconds, screen_seconds=screen_seconds, value_chunk=used_chunk,
                  initial_quantiles=np.quantile(init[init < 1e3], [0, .01, .05, .25, .5]).tolist() if (init < 1e3).any() else None,
                  feasible_fraction=float(np.mean(init < 1e3)),
                  corr_initial_vs_corpus_loss=float(np.corrcoef(init[init < 1e3], [r['corpus_loss'] for r, m in zip(rows, init) if m < 1e3])[0, 1]) if (init < 1e3).sum() > 3 else None,
                  selected=[rows[i] for i in order])

    def save(history):
        out.write_text(json.dumps(dict(result, history=history), indent=1))

    history, best = adam_bursts(obj, Z[order], steps, 8, on_rung=save)
    result.update(final_best=float(best.min()), final_quantiles=np.quantile(best[np.isfinite(best)], [0, .05, .25, .5]).tolist(),
                  initial_vs_final_rank_corr=float(np.corrcoef(np.argsort(np.argsort(init[order])), np.argsort(np.argsort(best)))[0, 1]),
                  burst_seconds=time.time() - t1 - screen_seconds)
    for i, b in zip(order, best):
        rows[i]['burst_best'] = float(b)
    result['selected'] = [rows[i] for i in order]
    out.write_text(json.dumps(dict(result, history=history), indent=1))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--clean', type=Path, required=True)
    parser.add_argument('--case', type=int, required=True)
    parser.add_argument('--top', type=int, default=4096)
    parser.add_argument('--pool', type=int, default=128)
    parser.add_argument('--steps', type=int, default=200)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    from jax import config
    config.update('jax_enable_x64', True)
    r = run(args.clean.resolve(), args.case, args.top, args.pool, args.steps, args.out)
    print(json.dumps({k: r[k] for k in ('case', 'screened', 'initial_quantiles', 'final_best', 'final_quantiles',
                                        'initial_vs_final_rank_corr', 'corr_initial_vs_corpus_loss')}))


if __name__ == '__main__':
    main()
