"""GEN1 (Nov 5): whole-design starts without transplanting any design, on the KL1/PF1 budget.

KL1 found that per-role values (independent draws) close 0.74 of NC1 power's gap to the library, and that the last
quarter is joint. GEN1 asks whether a donor's values *together* carry it, and whether a simple generative model of
whole designs reproduces it. Every arm writes resonant tunings at the bound (as KL1 role) and differs only in how
the other values are drawn:
  align      one donor per start, projected onto the target role by role (kl_sweep.role): each target key takes
             that donor's value for its role; roles the donor lacks fall back to the KL1 role pool
  gauss      samples of a Gaussian (in the objective's z coordinates) with the projected donors' mean and full
             covariance: a joint model, no donor copied
  gaussdiag  the same Gaussian with diagonal covariance: independent coordinates, the control for gauss
align − KL1 role is what a donor's joint operating point adds when mapped by role; library − align is what the
position-based transplant keeps beyond the role mapping; gauss − gaussdiag is what second-order structure carries.

    python gen_sweep.py --topology-seed T --out runs-gen1/r4-c1.json [--local --n 32 --deep-top 8]
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kl_sweep as K  # noqa: E402
import s2ft_base as B  # noqa: E402
from init_sweep import CHECKPOINTS, adam_run  # noqa: E402
from pf_sweep import TUNING_SAT  # noqa: E402
from skeleton_moves import kind, make_grad_eval  # noqa: E402

ARMS = ('align', 'gauss', 'gaussdiag')
RIDGE = 1e-6


def project(library, keys, target, pools_role, rng):
    """One row per donor outside the target's orbit: its value for each target key's role (fallback: role pool)."""
    orbit, rk = B.own_orbit(target), [K.role(k, target) for k in keys]
    rows, cover = [], []
    for e in library:
        if e['topology'] in orbit:
            continue
        mine = {}
        for k, v in e['kv'].items():
            r = K.role(k, e['topology'])
            if r is not None:
                mine.setdefault(r, []).append(float(v))
        x = np.array([mine[r][rng.integers(len(mine[r]))] if r in mine else
                      p[rng.integers(len(p))] for r, p in zip(rk, pools_role)])
        rows.append(x)
        cover.append(np.mean([r in mine for r in rk]))
    return np.array(rows), np.array(cover)


def resonate(x, tun, rng):
    x[:, tun] = np.where(rng.random((len(x), tun.sum())) < 0.5, 1.0, -1.0) * 360.0 * (1.0 - 2.0 * TUNING_SAT)
    return x


def write_starts(arm, P, keys, lb, ub, n, rng):
    tun = np.array([kind(k) == 'tuning' for k in keys])
    if arm == 'align':
        x = P[rng.permutation(n) % len(P)].copy()
    else:
        Z = B.bounded_to_z(np.clip(P, lb, ub), lb, ub)
        mu, cov = Z.mean(0), np.cov(Z, rowvar=False)
        cov = np.diag(np.diag(cov)) if arm == 'gaussdiag' else cov
        Zs = rng.multivariate_normal(mu, cov + RIDGE * np.eye(len(mu)), size=n, method='eigh')
        x = lb + (ub - lb) * B.sigmoid(Zs)
    return np.clip(resonate(x, tun, rng), lb, ub)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topology-seed', type=int, required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--arms', default=','.join(ARMS)); ap.add_argument('--n', type=int, default=1184)
    ap.add_argument('--steps', type=int, default=300); ap.add_argument('--deep-top', type=int, default=64)
    ap.add_argument('--deep-steps', type=int, default=1500); ap.add_argument('--chunk', type=int, default=32)
    ap.add_argument('--seed', type=int, default=20261105); ap.add_argument('--library', default='assets/lib-v4.json')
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
    lb, ub = bounds[0], bounds[1]
    library = json.loads(Path(a.library).read_text())['entries']
    pools_role, _, kinfo = K.knowledge(library, keys, target)
    P, cover = project(library, keys, target, pools_role, np.random.default_rng([a.seed, a.topology_seed, 99]))
    grad_eval = make_grad_eval(problem, bounds, a.chunk)
    res = dict(schema='learn2design.gen-sweep.v1', topology_seed=a.topology_seed, target=target, args=vars(a),
               host=socket.gethostname(), job_id=os.environ.get('SLURM_JOB_ID'), devices=[str(d) for d in jax.devices()],
               knowledge=kinfo, donors=len(P), role_coverage=dict(mean=float(cover.mean()), min=float(cover.min())),
               library_sha256=hashlib.sha256(Path(a.library).read_bytes()).hexdigest(),
               code_sha256={f: hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in
                            ('gen_sweep.py', 'kl_sweep.py', 'pf_sweep.py', 'init_sweep.py', 'skeleton_moves.py',
                             's2ft_base.py')},
               start_utc=dt.datetime.now(dt.timezone.utc).isoformat(), arms={})
    print(f'{target}: {len(P)} projected donors, role coverage {cover.mean():.2f}', flush=True)
    for arm in a.arms.split(','):
        t0 = time.time()
        X = write_starts(arm, P, keys, lb, ub, a.n, np.random.default_rng([a.seed, a.topology_seed, ARMS.index(arm)]))
        best, best_z, curve = adam_run(B.bounded_to_z(X, lb, ub), grad_eval, a.steps, set(CHECKPOINTS))
        top = np.argsort(best, kind='stable')[:a.deep_top]
        _, dz, dcurve = adam_run(best_z[top], grad_eval, a.deep_steps - a.steps, set(CHECKPOINTS), offset=a.steps)
        order = np.argsort(dcurve[a.deep_steps], kind='stable')[:16]
        res['arms'][arm] = dict(seconds=time.time() - t0, top=top.tolist(), keys=keys,
                                curve={str(s): curve[s].tolist() for s in sorted(curve)},
                                deep_curve={str(s): dcurve[s].tolist() for s in sorted(dcurve)},
                                best16_merit=dcurve[a.deep_steps][order].tolist(),
                                best16_x=(lb + (ub - lb) * B.sigmoid(dz[order])).tolist())
        d = np.sort(dcurve[a.deep_steps])
        print(f'{target} {arm}: best@{a.steps} {best.min():.4f}, best@{a.deep_steps} {d[0]:.4f}, {time.time() - t0:.0f}s',
              flush=True)
    res['finished_utc'] = dt.datetime.now(dt.timezone.utc).isoformat()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, 'x') as fh:
        json.dump(res, fh)


if __name__ == '__main__':
    main()
