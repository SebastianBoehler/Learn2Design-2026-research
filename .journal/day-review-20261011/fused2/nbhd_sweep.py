"""NB1 (Nov 6): the neighbourhood rule in UIFO, on the KL1/GEN1 budget (l2d-paper docs/2026-11-06-nbhd-protocol.md;
pre-registration docs/research/2026-11-06-nb1-protocol.md).

Every arm writes resonant tunings at the bound (as KL1 role and GEN1). The other values come from the donors outside
the target's orbit, each projected onto the target role by role (gen_sweep.project). Start r uses anchor
perm[r mod D], where perm is a random permutation of the D projected donors (stratified anchors). Each non-tuning
coordinate is drawn independently from the anchor's m nearest projected donors, including the anchor itself. Distance
is Euclidean in the objective's z coordinates over the non-tuning keys.
  local8, local32, local128   m = 8, 32, 128
m = 1 is GEN1 align (one projected donor per start). m = all, drawn per role from the role pool, is close to KL1 role.

    python nbhd_sweep.py --topology-seed T --out runs/nb1/r4-c1.json [--local --n 32 --deep-top 8]
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_sweep as G  # noqa: E402
import kl_sweep as K  # noqa: E402
import s2ft_base as B  # noqa: E402
from init_sweep import CHECKPOINTS, adam_run  # noqa: E402
from skeleton_moves import kind, make_grad_eval  # noqa: E402

M = {'local8': 8, 'local32': 32, 'local128': 128}


def neighbours(P, keys, lb, ub, m):
    """Index matrix (D, m): each projected donor's m nearest (itself first), Euclidean in z over non-tuning keys."""
    tun = np.array([kind(k) == 'tuning' for k in keys])
    Z = B.bounded_to_z(np.clip(P, lb, ub), lb, ub)[:, ~tun]
    sq = (Z ** 2).sum(1)
    D2 = sq[:, None] + sq[None, :] - 2.0 * Z @ Z.T
    np.fill_diagonal(D2, -np.inf)
    return np.argsort(D2, axis=1, kind='stable')[:, :m]


def write_starts(arm, P, keys, lb, ub, n, rng):
    near = neighbours(P, keys, lb, ub, M[arm])
    anchors = rng.permutation(len(P))[np.arange(n) % len(P)]
    x = P[near[anchors[:, None], rng.integers(M[arm], size=(n, P.shape[1]))], np.arange(P.shape[1])[None, :]]
    tun = np.array([kind(k) == 'tuning' for k in keys])
    return np.clip(G.resonate(x.astype(float), tun, rng), lb, ub)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topology-seed', type=int, required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--arms', default=','.join(M)); ap.add_argument('--n', type=int, default=1184)
    ap.add_argument('--steps', type=int, default=300); ap.add_argument('--deep-top', type=int, default=64)
    ap.add_argument('--deep-steps', type=int, default=1500); ap.add_argument('--chunk', type=int, default=32)
    ap.add_argument('--seed', type=int, default=20261106); ap.add_argument('--library', default='assets/lib-v4.json')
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
    P, cover = G.project(library, keys, target, pools_role, np.random.default_rng([a.seed, a.topology_seed, 99]))
    grad_eval = make_grad_eval(problem, bounds, a.chunk)
    res = dict(schema='learn2design.nbhd-sweep.v1', topology_seed=a.topology_seed, target=target, args=vars(a),
               host=socket.gethostname(), job_id=os.environ.get('SLURM_JOB_ID'), devices=[str(d) for d in jax.devices()],
               knowledge=kinfo, donors=len(P), role_coverage=dict(mean=float(cover.mean()), min=float(cover.min())),
               library_sha256=hashlib.sha256(Path(a.library).read_bytes()).hexdigest(),
               code_sha256={f: hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in
                            ('nbhd_sweep.py', 'gen_sweep.py', 'kl_sweep.py', 'pf_sweep.py', 'init_sweep.py',
                             'skeleton_moves.py', 's2ft_base.py')},
               start_utc=dt.datetime.now(dt.timezone.utc).isoformat(), arms={})
    print(f'{target}: {len(P)} projected donors, role coverage {cover.mean():.2f}', flush=True)
    for arm in a.arms.split(','):
        t0 = time.time()
        X = write_starts(arm, P, keys, lb, ub, a.n, np.random.default_rng([a.seed, a.topology_seed, list(M).index(arm)]))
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
