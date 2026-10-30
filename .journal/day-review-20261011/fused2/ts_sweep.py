"""TS1 (Oct 30): do type-matched transplants give deeper starts than S2fT's positional transplant?

On one target (fast core, z space as S2fT), each donor (the --top deepest lib-v4 entries plus data/deep20.json,
target orbit excluded) yields two starts:
  positional  s2ft_base.transplant (S2fT: value by grid key, whatever the component type there)
  typed       the positional start with every unit whose type differs from the donor's at that position replaced
              by the nearest same-type donor unit (cells.type_matched)
Both arms run --steps audition-style Adam steps (init_sweep.adam_run); the --deep-top best rows of each arm
continue to --deep-steps. Output: one JSON with per-donor merit curves for both arms.

    python ts_sweep.py --topology-seed T --out runs-ts1/r4-c1.json
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cells  # noqa: E402
import s2ft_base as B  # noqa: E402
from init_sweep import CHECKPOINTS, adam_run  # noqa: E402
from skeleton_moves import make_grad_eval  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topology-seed', type=int, required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--library', default='assets/lib-v4.json'); ap.add_argument('--deep', default='data/deep20.json')
    ap.add_argument('--top', type=int, default=200); ap.add_argument('--steps', type=int, default=300)
    ap.add_argument('--deep-top', type=int, default=32); ap.add_argument('--deep-steps', type=int, default=1500)
    ap.add_argument('--chunk', type=int, default=32)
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
    orbit = B.own_orbit(target)
    lib = [dict(e, origin='lib') for e in json.loads(Path(a.library).read_text())['entries'] if e['topology'] not in orbit]
    lib = sorted(lib, key=lambda e: e['loss'])[:a.top]
    deep = [dict(e, origin='deep20') for e in json.loads(Path(a.deep).read_text())['entries'] if e['topology'] not in orbit]
    donors = lib + deep
    Xp = np.array([B.transplant(e['kv'], keys, lb, ub) for e in donors])
    typed = [cells.type_matched(x, keys, target, e['kv'], e['topology'], lb, ub) for x, e in zip(Xp, donors)]
    Xt = np.array([t[0] for t in typed])
    res = dict(schema='learn2design.ts-sweep.v1', topology_seed=a.topology_seed, target=target, args=vars(a),
               host=socket.gethostname(), job_id=os.environ.get('SLURM_JOB_ID'), devices=[str(d) for d in jax.devices()],
               code_sha256={f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
                            for f in ('ts_sweep.py', 'cells.py', 'init_sweep.py', 'skeleton_moves.py', a.library, a.deep)},
               start_utc=dt.datetime.now(dt.timezone.utc).isoformat(), arms={})
    t0 = time.time()
    for arm, X in (('positional', Xp), ('typed', Xt)):
        Z = B.bounded_to_z(X, lb, ub)
        best, best_z, curve = adam_run(Z, grad_eval, a.steps, set(CHECKPOINTS))
        top = np.argsort(best, kind='stable')[:a.deep_top]
        _, _, dcurve = adam_run(best_z[top], grad_eval, a.deep_steps - a.steps, set(CHECKPOINTS), offset=a.steps)
        pos = {int(j): k for k, j in enumerate(top)}
        rows = []
        for j, e in enumerate(donors):
            c = {str(s): float(curve[s][j]) for s in sorted(curve)}
            if j in pos:
                c.update({str(s): float(dcurve[s][pos[j]]) for s in sorted(dcurve)})
            rows.append(dict(donor=j, origin=e['origin'], topology=e['topology'], topology_seed=e.get('topology_seed'),
                             donor_loss=e['loss'], hamming=B.hamming(e['topology'], target),
                             mapped_units=typed[j][1], curve=c))
        res['arms'][arm] = rows
        s = sorted(r['curve'][str(a.deep_steps)] for r in rows if str(a.deep_steps) in r['curve'])
        print(f'{target} {arm}: best@{a.deep_steps} {s[0]:.4f}, 8th {s[min(7, len(s) - 1)]:.4f}, {time.time() - t0:.0f}s',
              flush=True)
    res['finished_utc'] = dt.datetime.now(dt.timezone.utc).isoformat()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, 'x') as fh:
        json.dump(res, fh)


if __name__ == '__main__':
    main()
