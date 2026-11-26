"""HV1 (Nov 26): does an evaluation-heavy multistart reach the leaders' early depth once the simulator is ~20x faster?

seament reached -0.78 at 60 min and -0.93 at 4 h with ~137k Objective calls; our S2fTX is +0.33/-0.18 at 15/60 min.
PF1 found resonant starts reach the deep basin "only by luck" (best below 0 on 12/20, 8th best above 0 everywhere)
and library starts reach it as a population. With differometor_fast the ticket count per hour grows ~20x, so this
runner spends a wall-clock budget on successive halving over many starts and logs the best feasible merit against
wall time (compile included, as in the official clock).

Arms
  resonly   NC1 power starts with every tuning saturated at +-360 (PF1's resonly, exactly)
  lib       lib-v4 transplants of every donor outside the target's own orbit (INIT1's sweep starts)
Schedule (rungs): all starts for R0 steps, keep the best 1/4 for R1 more, keep 1/4 for R2 more, then the best
--final-k rows continue in blocks of --block steps until the budget ends. Each rung restarts Adam's moments and the
audition learning-rate decay (S2fT's audition update).

    python halving_sweep.py --topology-seed T --arm resonly --out runs-hv1/r4-c1-resonly.json [--budget-s 3600]
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s2ft_base as B  # noqa: E402
from nc_sweep import ARMS as NC1_ARMS, starts  # noqa: E402
from skeleton_moves import kind, make_grad_eval  # noqa: E402

TUNING_SAT = 2e-6  # as pf_sweep.py
MARKS_S = (900, 1800, 3600, 7200, 14400)


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


class Clock:
    """Global best merit against wall time since process start; stops work when the budget is spent."""

    def __init__(self, t0, budget):
        self.t0, self.budget, self.best, self.best_z, self.trace, self.evals = t0, budget, np.inf, None, [], 0

    def elapsed(self):
        return time.time() - self.t0

    def out(self):
        return self.elapsed() >= self.budget

    def see(self, merits, z):
        self.evals += len(merits)
        j = int(np.argmin(merits))
        if merits[j] < self.best:
            self.best, self.best_z = float(merits[j]), z[j].copy()
            self.trace.append((round(self.elapsed(), 2), self.best, self.evals))


def rung(z0, grad_eval, steps, clock):
    """Audition Adam on all rows for up to `steps` steps; returns per-row best merit and z."""
    z = np.array(z0, dtype=np.float64)
    m, v = np.zeros_like(z), np.zeros_like(z)
    best, best_z = np.full(len(z), np.inf), z.copy()
    done = 0
    for s in range(1, steps + 1):
        merits, grads = grad_eval(z)
        clock.see(merits, z)
        better = merits < best
        best[better], best_z[better] = merits[better], z[better]
        done = s
        if clock.out():
            break
        m, v, step = B.adam_direction(m, v, B.sanitize_grad(grads), s)
        z -= B.audition_lr(s, steps) * step
    return best, best_z, done


def build_starts(a, keys, lb, ub, target):
    if a.arm == 'resonly':
        X = starts('power', keys, lb, ub, a.n0, np.random.default_rng([a.nc1_seed, a.topology_seed,
                                                                        NC1_ARMS.index('power')]), a.margin)
        rng = np.random.default_rng([a.seed, a.topology_seed])
        tun = np.array([kind(k) == 'tuning' for k in keys])
        X[:, tun] = np.where(rng.random((a.n0, tun.sum())) < 0.5, 1.0, -1.0) * 360.0 * (1.0 - 2.0 * TUNING_SAT)
        return X, dict(n=a.n0)
    library = B.load_library(a.library)
    orbit = B.own_orbit(target)
    lib = [e for e in library if e['topology'] not in orbit]
    X = np.array([B.transplant(e['kv'], keys, lb, ub) for e in lib])
    return X, dict(n=len(lib), library_sha256=hashlib.sha256(Path(a.library).read_bytes()).hexdigest())


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser()
    ap.add_argument('--topology-seed', type=int, required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--arm', choices=('resonly', 'lib'), required=True)
    ap.add_argument('--library', default='assets/lib-v4.json'); ap.add_argument('--n0', type=int, default=2048)
    ap.add_argument('--rungs', default='100,300,1000'); ap.add_argument('--keep', type=float, default=0.25)
    ap.add_argument('--final-k', type=int, default=16); ap.add_argument('--block', type=int, default=500)
    ap.add_argument('--budget-s', type=float, default=3600.0); ap.add_argument('--chunk', type=int, default=64)
    ap.add_argument('--margin', type=float, default=0.02); ap.add_argument('--seed', type=int, default=20261102)
    ap.add_argument('--nc1-seed', type=int, default=20261031)  # PF1's resonly starts, paired start by start
    a = ap.parse_args()
    import jax
    jax.config.update('jax_enable_x64', True)
    import differometor_fast as dff
    obj = dff.make_fast_objective(a.topology_seed, kind='root', max_time=1e9)
    problem, bounds = obj._problem, np.asarray(obj.bounds, dtype=np.float64)
    keys = [B.pair_key(p) for p in obj.optimization_pairs]
    lb, ub = bounds[0], bounds[1]
    target = problem.topology_string
    X, info = build_starts(a, keys, lb, ub, target)
    grad_eval = make_grad_eval(problem, bounds, a.chunk)
    clock = Clock(t0, a.budget_s)
    z = B.bounded_to_z(X, lb, ub)
    log = []
    for i, steps in enumerate(int(s) for s in a.rungs.split(',')):
        tr = time.time()
        best, z, done = rung(z, grad_eval, steps, clock)
        keep = max(a.final_k, int(np.ceil(len(z) * a.keep)))
        order = np.argsort(best, kind='stable')
        log.append(dict(rung=i, rows=len(z), steps=done, seconds=round(time.time() - tr, 1),
                        best=float(best[order[0]]), kth=float(best[order[min(a.final_k, len(z)) - 1]]),
                        below0=int((best < 0).sum())))
        print(f'{target} {a.arm} rung {i}: {log[-1]}', flush=True)
        if clock.out():
            break
        z = z[order[:keep]]
    z = z[np.argsort(best, kind='stable')[:a.final_k]] if len(z) > a.final_k else z
    while not clock.out():
        tr = time.time()
        best, z, done = rung(z, grad_eval, a.block, clock)
        log.append(dict(rung='block', rows=len(z), steps=done, seconds=round(time.time() - tr, 1),
                        best=float(best.min()), below0=int((best < 0).sum())))
    marks = {str(s): min([b for t, b, _ in clock.trace if t <= s], default=None) for s in MARKS_S if s <= a.budget_s}
    res = dict(schema='learn2design.hv1.v1', topology_seed=a.topology_seed, target=target, arm=a.arm, args=vars(a),
               starts=info, host=socket.gethostname(), job_id=os.environ.get('SLURM_JOB_ID'),
               devices=[str(d) for d in jax.devices()], start_utc=dt.datetime.fromtimestamp(t0, dt.timezone.utc)
               .isoformat(), finished_utc=now(), evals=clock.evals, rungs=log, trace=clock.trace, best_at=marks,
               best=clock.best, best_x=(lb + (ub - lb) * B.sigmoid(clock.best_z)).tolist(), keys=keys,
               code_sha256={f: hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in
                            ('halving_sweep.py', 'nc_sweep.py', 'skeleton_moves.py', 's2ft_base.py')})
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, 'x') as fh:
        json.dump(res, fh)
    print(f'{target} {a.arm}: best {clock.best:.4f}, at {marks}, {clock.evals} evals', flush=True)


if __name__ == '__main__':
    main()
