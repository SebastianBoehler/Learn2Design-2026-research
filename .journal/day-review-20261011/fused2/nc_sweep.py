"""NC1 (Oct 31): do starts built without our library reach deeper than library transplants at equal cost?

Same target, budget and Adam schedule as INIT1 stage A (init_sweep.py: --n starts x --steps audition steps, the best
--deep-top continue to --deep-steps), which is the library control (data/init1-20261030/raw/isw-*/sweep.json).
Arms, all generated per target from rules (no library values):
  uniform   every coordinate uniform in its bounds (no prior)
  skeleton  every discrete-class coordinate at one of its class values with equal odds (mirror open / coupler 0.99 /
            wall; mass 10 g / 200 kg; length 0.1 m / 4 km; laser 0 / 200 W; squeezer 0 / 10 dB); tunings uniform
  power     power-routing prior: every laser at 200 W, squeezers off, spaces 4 km (p 0.8), masses 200 kg (p 0.9, else
            10 g), mirrors wall / coupler 0.99 / open with p 0.5 / 0.3 / 0.2; tunings uniform
Class values sit --margin inside the bounds (normalized), so Adam can still leave them.

    python nc_sweep.py --topology-seed T --out runs-nc1/r4-c1.json
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s2ft_base as B  # noqa: E402
from init_sweep import CHECKPOINTS, adam_run  # noqa: E402
from skeleton_moves import COUPLER_R, kind, make_grad_eval  # noqa: E402

ARMS = ('uniform', 'skeleton', 'power')
POWER_P = dict(length=0.8, mass=0.9)  # probability of the high class value in the power arm
MIRROR_P = dict(skeleton=(1 / 3, 1 / 3, 1 / 3), power=(0.2, 0.3, 0.5))  # open, coupler, wall


def starts(arm, keys, lb, ub, n, rng, margin):
    """n bounded start vectors for one arm."""
    u = rng.random((n, len(keys)))  # normalized position in [0, 1]
    if arm == 'uniform':
        return lb + (ub - lb) * u
    lo, hi = margin, 1.0 - margin
    for i, k in enumerate(keys):
        c = kind(k)
        r = rng.random(n)
        if c == 'reflectivity':
            po, pc, _ = MIRROR_P[arm]
            cu = (COUPLER_R - lb[i]) / (ub[i] - lb[i])
            u[:, i] = np.where(r < po, lo, np.where(r < po + pc, cu, hi))
        elif c in ('mass', 'length'):
            p = 0.5 if arm == 'skeleton' else POWER_P[c]
            u[:, i] = np.where(r < p, hi, lo)
        elif c == 'power':
            u[:, i] = np.where(r < 0.5, hi, lo) if arm == 'skeleton' else hi
        elif c == 'db':
            u[:, i] = np.where(r < 0.5, hi, lo) if arm == 'skeleton' else lo
    return lb + (ub - lb) * u


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topology-seed', type=int, required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--arms', default=','.join(ARMS)); ap.add_argument('--n', type=int, default=1184)
    ap.add_argument('--steps', type=int, default=300); ap.add_argument('--deep-top', type=int, default=64)
    ap.add_argument('--deep-steps', type=int, default=1500); ap.add_argument('--margin', type=float, default=0.02)
    ap.add_argument('--chunk', type=int, default=32); ap.add_argument('--seed', type=int, default=20261031)
    a = ap.parse_args()
    import jax
    jax.config.update('jax_enable_x64', True)
    import differometor_fast as dff
    obj = dff.make_fast_objective(a.topology_seed, kind='root', max_time=1e9)
    target = str(obj.problem_spec['params']['topology'])
    keys = [B.pair_key(p) for p in obj.optimization_pairs]
    bounds = np.asarray(obj.bounds, dtype=np.float64)
    lb, ub = bounds[0], bounds[1]
    grad_eval = make_grad_eval(obj._problem, bounds, a.chunk)
    res = dict(schema='learn2design.nc-sweep.v1', topology_seed=a.topology_seed, target=target, args=vars(a),
               host=socket.gethostname(), job_id=os.environ.get('SLURM_JOB_ID'), devices=[str(d) for d in jax.devices()],
               code_sha256={f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
                            for f in ('nc_sweep.py', 'init_sweep.py', 'skeleton_moves.py', 's2ft_base.py')},
               start_utc=dt.datetime.now(dt.timezone.utc).isoformat(), arms={})
    for arm in a.arms.split(','):
        rng = np.random.default_rng([a.seed, a.topology_seed, ARMS.index(arm)])
        Z = B.bounded_to_z(starts(arm, keys, lb, ub, a.n, rng, a.margin), lb, ub)
        t0 = time.time()
        best, best_z, curve = adam_run(Z, grad_eval, a.steps, set(CHECKPOINTS))
        top = np.argsort(best, kind='stable')[:a.deep_top]
        _, dz, dcurve = adam_run(best_z[top], grad_eval, a.deep_steps - a.steps, set(CHECKPOINTS), offset=a.steps)
        best16 = np.argsort(dcurve[a.deep_steps], kind='stable')[:16]  # kept for a 4 h confirmation stage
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
