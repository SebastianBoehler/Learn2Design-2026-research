"""GM1 offline start check (the INIT1/NC1/PF1/KL1 kind): on one target, run every arm's starts for --steps Adam steps
with S2fT's audition update (init_sweep.adam_run), continue the best --deep-top of each arm to --deep-steps, and record
the merit curves and each arm's best 16 designs. Starts are precomputed off-cluster (lab/gm1/sample.py) into one
.npz per target: `keys` (target key order, checked against the problem), `arm_<name>` (n, keys) bounded values.
Same budget and schema as fused2/kl_sweep.py, so arms are comparable with KL1/PZ1 at equal count.

    python gm_sweep.py --topology-seed T --starts starts/f3-c1.npz --out runs/f3-c1.json [--local --n 32]
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s2ft_base as B  # noqa: E402
from init_sweep import CHECKPOINTS, adam_run  # noqa: E402
from skeleton_moves import make_grad_eval  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topology-seed', type=int, required=True); ap.add_argument('--starts', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--arms', default='')
    ap.add_argument('--n', type=int, default=0, help='first n starts per arm (0 = all)')
    ap.add_argument('--steps', type=int, default=300); ap.add_argument('--deep-top', type=int, default=64)
    ap.add_argument('--deep-steps', type=int, default=1500); ap.add_argument('--chunk', type=int, default=32)
    ap.add_argument('--local', action='store_true')
    a = ap.parse_args()
    import jax
    jax.config.update('jax_enable_x64', True)
    if a.local:
        from dfbench.problems import UIFOProblem
        problem = UIFOProblem(size=3, n_frequencies=50, topology_seed=a.topology_seed)
        pairs, bounds, target = problem.optimization_pairs, np.asarray(problem.bounds, float), problem.topology_string
    else:
        import differometor_fast as dff
        obj = dff.make_fast_objective(a.topology_seed, kind='root', max_time=1e9)
        problem, pairs, bounds = obj._problem, obj.optimization_pairs, np.asarray(obj.bounds, dtype=np.float64)
        target = str(obj.problem_spec['params']['topology'])
    keys = [B.pair_key(p) for p in pairs]
    S = np.load(a.starts, allow_pickle=False)
    if list(S['keys']) != keys or str(S['target']) != target:
        raise SystemExit(f'starts file does not match topology seed {a.topology_seed} ({target})')
    lb, ub = bounds[0], bounds[1]
    arms = a.arms.split(',') if a.arms else sorted(k[4:] for k in S.files if k.startswith('arm_'))
    grad_eval = make_grad_eval(problem, bounds, a.chunk)
    me = Path(__file__).resolve()
    res = dict(schema='learn2design.gm1-sweep.v1', topology_seed=a.topology_seed, target=target, args=vars(a),
               host=socket.gethostname(), job_id=os.environ.get('SLURM_JOB_ID'), devices=[str(d) for d in jax.devices()],
               starts_sha256=hashlib.sha256(Path(a.starts).read_bytes()).hexdigest(),
               code_sha256={f: hashlib.sha256((me.parent / f).read_bytes()).hexdigest() for f in
                            ('gm_sweep.py', 'init_sweep.py', 'skeleton_moves.py', 's2ft_base.py')},
               start_utc=dt.datetime.now(dt.timezone.utc).isoformat(), arms={})
    for arm in arms:
        t0 = time.time()
        X = np.clip(np.asarray(S[f'arm_{arm}'], np.float64), lb, ub)
        X = X[:a.n] if a.n else X
        best, best_z, curve = adam_run(B.bounded_to_z(X, lb, ub), grad_eval, a.steps, set(CHECKPOINTS))
        top = np.argsort(best, kind='stable')[:a.deep_top]
        _, dz, dcurve = adam_run(best_z[top], grad_eval, a.deep_steps - a.steps, set(CHECKPOINTS), offset=a.steps)
        order = np.argsort(dcurve[a.deep_steps], kind='stable')[:16]
        res['arms'][arm] = dict(seconds=time.time() - t0, n=len(X), top=top.tolist(),
                                curve={str(s): curve[s].tolist() for s in sorted(curve)},
                                deep_curve={str(s): dcurve[s].tolist() for s in sorted(dcurve)},
                                best16_merit=dcurve[a.deep_steps][order].tolist(),
                                best16_x=(lb + (ub - lb) * B.sigmoid(dz[order])).tolist())
        d = np.sort(dcurve[a.deep_steps])
        print(f'{target} {arm}: n {len(X)}, best@0 {curve[0].min():.4f}, best@{a.steps} {best.min():.4f}, '
              f'best@{a.deep_steps} {d[0]:.4f}, {time.time() - t0:.0f}s', flush=True)
    res['keys'] = keys
    res['finished_utc'] = dt.datetime.now(dt.timezone.utc).isoformat()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, 'x') as fh:
        json.dump(res, fh)


if __name__ == '__main__':
    main()
