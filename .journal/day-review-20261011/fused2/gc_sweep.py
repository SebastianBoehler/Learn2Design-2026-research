"""GC1 (Oct 31): can structure emerge from schedules instead of from library donors?

Two transfers from other fields, on the NC1 budget (--n starts x --steps, best --deep-top to --deep-steps on the true
objective; INIT1 stage A is the library control, NC1 uniform the no-schedule control):
  relax      NC1's uniform starts (same seeds), power limits relaxed 10x at step 1 and tightened log-linearly to the
             true limits at step --relax-end (continuation / homotopy)
  grayplain  "gray" starts: every class coordinate (mirror, mass, length, laser, squeezer) near the middle of its range
             (normalized u = sigmoid(N(0, --gray-sd))); other coordinates uniform as in NC1
  gray       gray starts plus a hardening penalty lam(s) * mean distance of class coordinates to their nearest class
             value (mirror open / coupler / wall; others low / high), lam ramped 0 -> --lam-max over
             [--harden-start, --steps] (density method with penalisation continuation, as in topology optimisation)
  grayrelax  gray starts, hardening and power relaxation together
The step's update follows the scheduled objective; best-so-far is tracked on the true merit from the same forward
pass, so every arm spends the same evaluations as NC1 and INIT1 stage A.

    python gc_sweep.py --topology-seed T --out runs-gc1/r4-c1.json
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s2ft_base as B  # noqa: E402
from init_sweep import CHECKPOINTS, adam_run  # noqa: E402
from nc_sweep import ARMS as NC_ARMS, starts  # noqa: E402
from skeleton_moves import COUPLER_R, kind, make_grad_eval  # noqa: E402

ARMS = ('relax', 'grayplain', 'gray', 'grayrelax')
CLASS = ('reflectivity', 'mass', 'length', 'power', 'db')


def gray_starts(keys, lb, ub, n, rng, sd):
    u = rng.random((n, len(keys)))
    cl = np.array([kind(k) in CLASS for k in keys])
    u[:, cl] = 1.0 / (1.0 + np.exp(-rng.normal(0.0, sd, (n, cl.sum()))))
    return lb + (ub - lb) * u


def schedules(arm, s, a):
    scale = 10.0 ** max(0.0, 1.0 - s / a.relax_end) if 'relax' in arm else 1.0
    lam = a.lam_max * min(max((s - a.harden_start) / (a.steps - a.harden_start), 0.0), 1.0) \
        if arm in ('gray', 'grayrelax') else 0.0
    return scale, lam


def make_sched_eval(problem, keys, bounds, chunk):
    """z -> (true merit, gradient of the scheduled objective) for given (power scale, lam)."""
    import jax, jax.numpy as jnp
    from dfbench.problems.base_problem import squashed_relu_penalty as pen
    from differometor.components import (DETECTOR_POWER_THRESHOLD as TD, HARD_SIDE_POWER_THRESHOLD as TH,
                                         SOFT_SIDE_POWER_THRESHOLD as TS)
    bj = jnp.asarray(bounds)
    two = jnp.asarray([kind(k) in ('mass', 'length', 'power', 'db') for k in keys], dtype=jnp.float64)
    refl = jnp.asarray([kind(k) == 'reflectivity' for k in keys], dtype=jnp.float64)
    uc = jnp.asarray((COUPLER_R - bounds[0]) / (bounds[1] - bounds[0]))
    ncls = float(np.sum(two) + np.sum(refl))

    def f(z, scale, lam):
        u = jax.nn.sigmoid(z)
        loss, aux = problem.objective_function_aux(bj[0] + (bj[1] - bj[0]) * u)
        pv = aux['power_values']
        relaxed = (jnp.sum(pen(pv['hard'].squeeze(1), scale * TH)) + jnp.sum(pen(pv['soft'].squeeze(1), scale * TS))
                   + jnp.sum(pen(pv['detector'].squeeze(1), scale * TD)))
        d2 = jnp.minimum(u, 1.0 - u)
        hard = jnp.sum(two * d2 + refl * jnp.minimum(d2, jnp.abs(u - uc))) / ncls
        return aux['sensitivity_loss'] + relaxed + lam * hard, (loss, aux['is_feasible'], aux['penalty'])

    vg = jax.jit(jax.vmap(jax.value_and_grad(f, has_aux=True), in_axes=(0, None, None)))

    def ev(z, scale, lam):
        n, pad = len(z), (-len(z)) % chunk
        zz = np.concatenate([z, np.repeat(z[-1:], pad, axis=0)]) if pad else z
        parts = []
        for i in range(0, len(zz), chunk):
            (_, (loss, feas, p)), g = vg(jnp.asarray(zz[i:i + chunk]), scale, lam)
            parts.append((np.asarray(loss), np.asarray(feas), np.asarray(p), np.asarray(g)))
        loss, feas, p, g = (np.concatenate([q[k] for q in parts])[:n] for k in range(4))
        return B.merit(loss, feas.astype(bool), p), g.astype(np.float64)
    return ev


def sched_run(z0, ev, arm, a):
    """init_sweep.adam_run with the arm's schedules; best and checkpoints on the true merit."""
    z = np.array(z0, dtype=np.float64)
    m, v = np.zeros_like(z), np.zeros_like(z)
    best, best_z, curve = np.full(len(z), np.inf), z.copy(), {}
    for s in range(1, a.steps + 1):
        merits, grads = ev(z, *schedules(arm, s, a))
        better = merits < best
        best[better], best_z[better] = merits[better], z[better]
        if s - 1 in CHECKPOINTS:
            curve[s - 1] = best.copy()
        m, v, step = B.adam_direction(m, v, B.sanitize_grad(grads), s)
        z -= B.audition_lr(s, a.steps) * step
    merits, _ = ev(z, 1.0, 0.0)
    better = merits < best
    best[better], best_z[better] = merits[better], z[better]
    curve[a.steps] = best.copy()
    return best, best_z, curve


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topology-seed', type=int, required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--arms', default=','.join(ARMS)); ap.add_argument('--n', type=int, default=1184)
    ap.add_argument('--steps', type=int, default=300); ap.add_argument('--deep-top', type=int, default=64)
    ap.add_argument('--deep-steps', type=int, default=1500); ap.add_argument('--chunk', type=int, default=32)
    ap.add_argument('--nc-seed', type=int, default=20261031); ap.add_argument('--seed', type=int, default=20261101)
    ap.add_argument('--gray-sd', type=float, default=0.5); ap.add_argument('--lam-max', type=float, default=2.0)
    ap.add_argument('--harden-start', type=int, default=100); ap.add_argument('--relax-end', type=int, default=200)
    a = ap.parse_args()
    import jax
    jax.config.update('jax_enable_x64', True)
    import differometor_fast as dff
    obj = dff.make_fast_objective(a.topology_seed, kind='root', max_time=1e9)
    target = str(obj.problem_spec['params']['topology'])
    keys = [B.pair_key(p) for p in obj.optimization_pairs]
    bounds = np.asarray(obj.bounds, dtype=np.float64)
    lb, ub = bounds[0], bounds[1]
    ev = make_sched_eval(obj._problem, keys, bounds, a.chunk)
    grad_eval = make_grad_eval(obj._problem, bounds, a.chunk)
    res = dict(schema='learn2design.gc-sweep.v1', topology_seed=a.topology_seed, target=target, args=vars(a),
               host=socket.gethostname(), job_id=os.environ.get('SLURM_JOB_ID'), devices=[str(d) for d in jax.devices()],
               code_sha256={f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
                            for f in ('gc_sweep.py', 'nc_sweep.py', 'init_sweep.py', 'skeleton_moves.py', 's2ft_base.py')},
               start_utc=dt.datetime.now(dt.timezone.utc).isoformat(), arms={})
    for arm in a.arms.split(','):
        if arm == 'relax':  # exactly NC1's uniform starts
            X = starts('uniform', keys, lb, ub, a.n, np.random.default_rng([a.nc_seed, a.topology_seed,
                                                                             NC_ARMS.index('uniform')]), 0.02)
        else:  # the three gray arms share their starts
            X = gray_starts(keys, lb, ub, a.n, np.random.default_rng([a.seed, a.topology_seed, 1]), a.gray_sd)
        t0 = time.time()
        best, best_z, curve = sched_run(B.bounded_to_z(X, lb, ub), ev, arm, a)
        top = np.argsort(best, kind='stable')[:a.deep_top]
        _, dz, dcurve = adam_run(best_z[top], grad_eval, a.deep_steps - a.steps, set(CHECKPOINTS), offset=a.steps)
        best16 = np.argsort(dcurve[a.deep_steps], kind='stable')[:16]
        res['arms'][arm] = dict(seconds=time.time() - t0, top=top.tolist(), keys=keys,
                                curve={str(s): curve[s].tolist() for s in sorted(curve)},
                                deep_curve={str(s): dcurve[s].tolist() for s in sorted(dcurve)},
                                best16_merit=dcurve[a.deep_steps][best16].tolist(),
                                best16_x=(lb + (ub - lb) * B.sigmoid(dz[best16])).tolist())
        d = np.sort(dcurve[a.deep_steps])
        print(f'{target} {arm}: best@{a.steps} {best.min():.4f}, best@{a.deep_steps} {d[0]:.4f}, 8th {d[min(7, len(d) - 1)]:.4f}, '
              f'{time.time() - t0:.0f}s', flush=True)
    res['finished_utc'] = dt.datetime.now(dt.timezone.utc).isoformat()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, 'x') as fh:
        json.dump(res, fh)


if __name__ == '__main__':
    main()
