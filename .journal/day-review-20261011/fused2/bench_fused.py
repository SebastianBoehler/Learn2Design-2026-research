"""Post-commit steps/s: S2fT per-call path vs the S2fTX fused kernel, at batch 2/4/8.

per-call  = S2fT's post-commit iteration: obj.vmap_value_and_grad_aux (logged, jit_vmaps on
            or off) + numpy merit / sanitise / Adam / rescue check + budget_progress_fraction.
fused     = one fused_kernel dispatch of K steps + host bookkeeping (no improvement logging).
    PYTHONPATH=<differometor-fast>/src:. python bench_fused.py [--k 32] [--batches 2 4 8] [--out f.json]
"""
import argparse, json, os, sys, time

import jax, jax.numpy as jnp, numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import differometor_fast as dff  # noqa: E402
import s2ft_base as B  # noqa: E402
from fused_kernel import bias_corrections, build_fused_step, init_state  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--k', type=int, default=32); ap.add_argument('--batches', type=int, nargs='+', default=[2, 4, 8])
ap.add_argument('--steps', type=int, default=64); ap.add_argument('--seed', type=int, default=1491006541)
ap.add_argument('--out', default=None)
a = ap.parse_args()
rows = []
for jv in (False, True):
    o = dff.make_fast_objective(a.seed, jit_vmaps=jv, max_time=1e6, verbose=0, save_batched_params_history=True,
                                save=['is_feasible', 'batched_loss', 'batched_is_feasible'])
    o.set_space_mode(True, unit_mapping=jax.nn.sigmoid, inverse_unit_mapping=B._inverse_unit_mapping)
    for b in a.batches:
        o.warmup_vmap_value_and_grad_aux(batch_size=b)
    o.start_logging()
    for b in a.batches:
        z = np.random.default_rng(0).normal(0, 1.5, (b, len(o.optimization_pairs)))
        m, v, best, best_z = np.zeros_like(z), np.zeros_like(z), np.full(b, np.inf), z.copy()
        o.vmap_value_and_grad_aux(jnp.asarray(z))
        t = time.perf_counter()
        for k in range(1, a.steps + 1):
            loss, g, aux = o.vmap_value_and_grad_aux(jnp.asarray(z))
            mer = B.merit(np.asarray(loss), np.asarray(aux['is_feasible']).astype(bool), np.asarray(aux['penalty']))
            better = mer < best; best[better], best_z[better] = mer[better], z[better]
            m, v, step = B.adam_direction(m, v, B.sanitize_grad(np.asarray(g, np.float64)), k)
            z = z - B.main_lr(o.budget_progress_fraction) * step
            _ = ~np.isfinite(z).all(axis=1) | ~np.isfinite(np.asarray(loss))
        dt = time.perf_counter() - t
        rows.append(dict(path='per-call', jit_vmaps=jv, batch=b, steps_per_s=a.steps / dt, ms_per_step=1e3 * dt / a.steps))
        print(rows[-1], flush=True)
    if jv:
        fused = build_fused_step(o.value_function_aux())
        for b in a.batches:
            z = np.random.default_rng(0).normal(0, 1.5, (b, len(o.optimization_pairs)))
            st, lr = init_state(z, np.full(b, np.inf), z), np.full(b, B.main_lr(0.5))
            st = tuple(np.asarray(x) for x in fused(st, lr, *bias_corrections(1, a.k)))  # compile
            n_disp = max(1, a.steps * 2 // a.k)
            t = time.perf_counter()
            for d in range(n_disp):
                st = tuple(np.asarray(x) for x in fused(st, lr, *bias_corrections(1 + (d + 1) * a.k, a.k)))
                _ = o.budget_progress_fraction
            dt = time.perf_counter() - t
            rows.append(dict(path=f'fused K={a.k}', jit_vmaps=True, batch=b, steps_per_s=n_disp * a.k / dt,
                             ms_per_step=1e3 * dt / (n_disp * a.k)))
            print(rows[-1], flush=True)
if a.out:
    json.dump(dict(device=str(jax.devices()[0]), k=a.k, rows=rows), open(a.out, 'w'), indent=1)
