"""PZ1 (Nov 2): is the lock a start value, a parametrisation problem, or both? Follows PF1, where resonant tunings
written into NC1's power starts closed 0.68 of their gap to library transplants (docs/research/2026-11-02-pf1-result.md).

Three arms on NC1's budget (--steps, best --deep-top to --deep-steps), each paired start by start with a measured arm:
  chart    NC1 power starts unchanged; mirror tunings optimised in S2fTC's log chart (t = 1e-10 sinh(w), wrapped to
           the nearest 180-deg multiple, chart.py index 'mirrors'), everything else in the usual sigmoid z.
           Paired with NC1 power: does a parametrisation that steps detuning by a constant factor find the lock alone?
  resmid   PF1 resonly's starts with every mirror tuning moved by -+360 deg to the middle of its box, the same
           physical value (mirrors are 180-deg periodic) where sigmoid steps are largest. Beamsplitter tunings keep
           resonly's value. Paired with resonly: does the lock survive without the bound's protection?
  librand  the library sweep's own transplant starts (INIT1 stage A) with every tuning redrawn uniformly in its box.
           Paired with the library: how much of the library's depth is its lock?
--local uses dfbench's UIFOProblem on the CPU instead of differometor_fast.

    python pz_sweep.py --topology-seed T --out runs-pz1/r4-c1.json [--local --n 32 --deep-top 8]
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s2ft_base as B  # noqa: E402
from chart import Chart  # noqa: E402
from init_sweep import CHECKPOINTS, adam_run  # noqa: E402
from nc_sweep import ARMS as NC1_ARMS, starts  # noqa: E402
from pf_sweep import TUNING_SAT  # noqa: E402
from skeleton_moves import kind, make_grad_eval  # noqa: E402

ARMS = ('chart', 'resmid', 'librand')


def chart_run(y0, grad_eval, chart, steps, ckpts, offset=0):
    """adam_run in chart coordinates y: mirror tunings in w, the rest in z; best_z is returned in Objective z."""
    y = np.array(y0, dtype=np.float64)
    m, v = np.zeros_like(y), np.zeros_like(y)
    best, best_z, curve = np.full(len(y), np.inf), chart.to_z(y), {}
    for s in range(1, steps + 1):
        z = chart.to_z(y)
        merits, gz = grad_eval(z)
        better = merits < best
        best[better], best_z[better] = merits[better], z[better]
        if s - 1 + offset in ckpts:
            curve[s - 1 + offset] = best.copy()
        m, v, step = B.adam_direction(m, v, B.sanitize_grad(chart.grad(y, gz)), s)
        y -= B.audition_lr(s, steps) * step
        chart.wrap(y)
    z = chart.to_z(y)
    merits, _ = grad_eval(z)
    better = merits < best
    best[better], best_z[better] = merits[better], z[better]
    curve[steps + offset] = best.copy()
    return best, best_z, curve


def library_starts(keys, lb, ub, target, library):
    """INIT1 stage A's transplant starts on this target (every donor outside the target's own orbit)."""
    lib = B.load_library(library)
    orbit = B.own_orbit(target)
    return np.array([B.transplant(e['kv'], keys, lb, ub) for e in lib if e['topology'] not in orbit])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topology-seed', type=int, required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--arms', default=','.join(ARMS)); ap.add_argument('--n', type=int, default=1184)
    ap.add_argument('--steps', type=int, default=300); ap.add_argument('--deep-top', type=int, default=64)
    ap.add_argument('--deep-steps', type=int, default=1500); ap.add_argument('--margin', type=float, default=0.02)
    ap.add_argument('--chunk', type=int, default=32); ap.add_argument('--local', action='store_true')
    ap.add_argument('--nc1-seed', type=int, default=20261031); ap.add_argument('--pf1-seed', type=int, default=20261102)
    ap.add_argument('--seed', type=int, default=20261103); ap.add_argument('--library', default='assets/lib-v4.json')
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
    lb, ub = bounds[0], bounds[1]
    tun = np.array([kind(k) == 'tuning' for k in keys])
    chart = Chart(keys, lb, ub, index='mirrors')
    # NC1 power starts, and PF1 resonly's tunings drawn exactly as pf_sweep.py does (same generator, same order)
    X = starts('power', keys, lb, ub, a.n, np.random.default_rng([a.nc1_seed, a.topology_seed, NC1_ARMS.index('power')]),
               a.margin)
    Xres = X.copy()
    Xres[:, tun] = np.where(np.random.default_rng([a.pf1_seed, a.topology_seed]).random((a.n, tun.sum())) < 0.5, 1.0, -1.0) \
        * 360.0 * (1.0 - 2.0 * TUNING_SAT)
    Xmid = Xres.copy()
    Xmid[:, chart.ci] -= np.sign(Xmid[:, chart.ci]) * 360.0
    grad_eval = make_grad_eval(problem, bounds, a.chunk)
    rng = np.random.default_rng([a.seed, a.topology_seed])
    res = dict(schema='learn2design.pz-sweep.v1', topology_seed=a.topology_seed, target=target, args=vars(a),
               host=socket.gethostname(), job_id=os.environ.get('SLURM_JOB_ID'), devices=[str(d) for d in jax.devices()],
               chart_index=chart.ci.tolist(), library_sha256=hashlib.sha256(Path(a.library).read_bytes()).hexdigest(),
               code_sha256={f: hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in
                            ('pz_sweep.py', 'chart.py', 'pf_sweep.py', 'nc_sweep.py', 'init_sweep.py', 'skeleton_moves.py',
                             's2ft_base.py')},
               start_utc=dt.datetime.now(dt.timezone.utc).isoformat(), arms={})
    for arm in a.arms.split(','):
        t0 = time.time()
        if arm == 'chart':
            best, best_z, curve = chart_run(chart.from_x(X), grad_eval, chart, a.steps, set(CHECKPOINTS))
            top = np.argsort(best, kind='stable')[:a.deep_top]
            _, dz, dcurve = chart_run(chart.from_z(best_z[top]), grad_eval, chart, a.deep_steps - a.steps,
                                      set(CHECKPOINTS), offset=a.steps)
        else:
            if arm == 'resmid':
                S = Xmid
            else:
                S = library_starts(keys, lb, ub, target, a.library)
                S[:, tun] = lb[tun] + (ub[tun] - lb[tun]) * rng.random((len(S), tun.sum()))
            best, best_z, curve = adam_run(B.bounded_to_z(S, lb, ub), grad_eval, a.steps, set(CHECKPOINTS))
            top = np.argsort(best, kind='stable')[:a.deep_top]
            _, dz, dcurve = adam_run(best_z[top], grad_eval, a.deep_steps - a.steps, set(CHECKPOINTS), offset=a.steps)
        order = np.argsort(dcurve[a.deep_steps], kind='stable')[:16]
        res['arms'][arm] = dict(seconds=time.time() - t0, n=len(best), top=top.tolist(), keys=keys,
                                curve={str(s): curve[s].tolist() for s in sorted(curve)},
                                deep_curve={str(s): dcurve[s].tolist() for s in sorted(dcurve)},
                                best16_merit=dcurve[a.deep_steps][order].tolist(),
                                best16_x=(lb + (ub - lb) * B.sigmoid(dz[order])).tolist())
        d = np.sort(dcurve[a.deep_steps])
        print(f'{target} {arm}: n {len(best)}, best@{a.steps} {best.min():.4f}, best@{a.deep_steps} {d[0]:.4f}, '
              f'{time.time() - t0:.0f}s', flush=True)
    res['finished_utc'] = dt.datetime.now(dt.timezone.utc).isoformat()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, 'x') as fh:
        json.dump(res, fh)


if __name__ == '__main__':
    main()
