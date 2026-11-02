"""KL1 (Nov 2): a knowledge library instead of a design library. Starts are written from what solved designs share,
read out of the donor library as value distributions, without transplanting any design.

The reader (`role`) maps every parameter to a physical role from the topology string alone: port components by
their port type (L, S, D, H), port mirrors and their spaces by the port behind them, cell mirrors by cell letter and
what the side faces (another cell or a port type), beamsplitter centres by cell letter, inter-cell spaces by the two
cell letters. The knowledge library is, per role, the values every donor outside the target's C4 orbit (as S2fT's
transplant pool) gives that role. Three arms on the NC1/PF1 budget, each a rung further up the ladder from PF1's
resonly (lock only, 0.68 of the gap) towards library transplants (1.0):
  marg     tunings resonant as resonly; every other value drawn from the donors' pooled marginal of its property
  role     tunings resonant; every other value drawn from the donors' values for its role (fallback: property)
  roletun  role, with tunings also drawn from their role (the library's own detunings, not forced resonance)
Values are drawn independently per coordinate, so no donor's joint operating point survives; library − roletun is
what the solved joint values add. --local uses dfbench's UIFOProblem on the CPU.

    python kl_sweep.py --topology-seed T --out runs-kl1/r4-c1.json [--local --n 32 --deep-top 8]
"""
import argparse, datetime as dt, hashlib, json, os, re, socket, sys, time
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s2ft_base as B  # noqa: E402
from init_sweep import CHECKPOINTS, adam_run  # noqa: E402
from pf_sweep import TUNING_SAT  # noqa: E402
from skeleton_moves import kind, make_grad_eval  # noqa: E402

ARMS = ('marg', 'role', 'roletun')
BOUNDARY = ('01', '02', '03', '10', '14', '20', '24', '30', '34', '41', '42', '43')
INTERIOR = tuple(f'{r}{c}' for r in '123' for c in '123')
STEP = dict(l=(0, -1), r=(0, 1), t=(-1, 0), b=(1, 0))


def role(key, topology):
    """Physical role of a parameter key on this topology (a tuple), or None if it is not recognised."""
    cells, ports = (dict(zip(names, part)) for names, part in zip((INTERIOR, BOUNDARY), topology.split('-')))
    prop = 'length' if 'length' in key else B.property_token(key)
    names = re.findall(r"[a-z]+\d\d(?:_[a-z]+\d\d)?", key.split('|', 1)[0])
    if not names:
        return None
    name = names[0].replace('sus', '')
    if prop == 'length':
        a, b = name.split('_')
        port = [m[1:] for m in (a, b) if m[0] == 'm' and m[1:] in ports and len(m) == 3]
        if port:
            return ('length', 'port', ports[port[0]])
        return ('length', 'cells', *sorted(cells[m[-2:]] for m in (a, b)))
    if name.startswith('boundary'):
        return (prop, 'port', ports[name[-2:]])
    if name.startswith('center'):
        return (prop, 'center', cells[name[-2:]])
    if name[0] == 'm' and len(name) == 3:
        return (prop, 'port-mirror', ports[name[1:]])
    if name[0] == 'm' and len(name) == 4 and name[1] in STEP:
        r, c = int(name[2]), int(name[3])
        dr, dc = STEP[name[1]]
        face = f'{r + dr}{c + dc}'
        return (prop, 'cell-mirror', cells[name[2:]], name[1], ports.get(face, 'cell'))
    return None


def knowledge(library, target_keys, target):
    """Per target key: the donor values for its role and for its property (outside the target's own orbit)."""
    orbit = B.own_orbit(target)
    by_role, by_prop = defaultdict(list), defaultdict(list)
    for e in library:
        if e['topology'] in orbit:
            continue
        for k, v in e['kv'].items():
            prop = 'length' if 'length' in k else B.property_token(k)
            by_prop[prop].append(float(v))
            r = role(k, e['topology'])
            if r is not None:
                by_role[r].append(float(v))
    rk = [role(k, target) for k in target_keys]
    pk = ['length' if 'length' in k else B.property_token(k) for k in target_keys]
    return [np.array(by_role.get(r) or by_prop[p]) for r, p in zip(rk, pk)], [np.array(by_prop[p]) for p in pk], \
        dict(roles_found=int(sum(bool(by_role.get(r)) for r in rk)), keys=len(target_keys),
             roles=len(by_role), donors=int(sum(e['topology'] not in orbit for e in library)))


def write_starts(arm, pools_role, pools_prop, keys, lb, ub, n, rng):
    tun = np.array([kind(k) == 'tuning' for k in keys])
    pools = pools_prop if arm == 'marg' else pools_role
    x = np.empty((n, len(keys)))
    for i, p in enumerate(pools):
        x[:, i] = p[rng.integers(len(p), size=n)] if len(p) else lb[i] + (ub[i] - lb[i]) * rng.random(n)
    if arm != 'roletun':
        x[:, tun] = np.where(rng.random((n, tun.sum())) < 0.5, 1.0, -1.0) * 360.0 * (1.0 - 2.0 * TUNING_SAT)
    return np.clip(x, lb, ub)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topology-seed', type=int, required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--arms', default=','.join(ARMS)); ap.add_argument('--n', type=int, default=1184)
    ap.add_argument('--steps', type=int, default=300); ap.add_argument('--deep-top', type=int, default=64)
    ap.add_argument('--deep-steps', type=int, default=1500); ap.add_argument('--chunk', type=int, default=32)
    ap.add_argument('--seed', type=int, default=20261104); ap.add_argument('--library', default='assets/lib-v4.json')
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
    pools_role, pools_prop, kinfo = knowledge(json.loads(Path(a.library).read_text())['entries'], keys, target)
    grad_eval = make_grad_eval(problem, bounds, a.chunk)
    res = dict(schema='learn2design.kl-sweep.v1', topology_seed=a.topology_seed, target=target, args=vars(a),
               host=socket.gethostname(), job_id=os.environ.get('SLURM_JOB_ID'), devices=[str(d) for d in jax.devices()],
               knowledge=kinfo, library_sha256=hashlib.sha256(Path(a.library).read_bytes()).hexdigest(),
               code_sha256={f: hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in
                            ('kl_sweep.py', 'pf_sweep.py', 'init_sweep.py', 'skeleton_moves.py', 's2ft_base.py')},
               start_utc=dt.datetime.now(dt.timezone.utc).isoformat(), arms={})
    print(f'{target}: knowledge {kinfo}', flush=True)
    for j, arm in enumerate(a.arms.split(',')):
        t0 = time.time()
        X = write_starts(arm, pools_role, pools_prop, keys, lb, ub, a.n,
                         np.random.default_rng([a.seed, a.topology_seed, ARMS.index(arm)]))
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
