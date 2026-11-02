"""PF1 prototype (Nov 1): starts built from the deep class's power routing instead of from library donors.

Deep designs route one carrier through 2-3 long arms in series, joined at directional-beamsplitter (dbs) cells, each
arm near the 3.5 MW limit (review-fable/review-physics.md; R3 c2 at -0.73 runs mr23|m24, mb23|mt33 and mr33|m34 at
3.49 MW through dbs 23 and 33). NC1's "power" arm only sampled class values independently and its best starts carry at
most one such arm, and only 3-4 % of their tunings are resonant (within 0.01 deg of k * 180) against 81 % in library
endpoints, which sit saturated at the +-360 bounds where Adam barely moves them (PF0 note, Nov 1). Three arms on the
NC1 budget (--steps total, best --deep-top to --deep-steps), all from NC1's own power starts (same seed, so each arm is
paired start by start with NC1 power):
  resonly     every tuning saturated at +-360 (resonant, protected by the sigmoid), nothing else changed
  pfres       resonly plus one random chain of 2-3 legs joined at dbs cells: legs 4 km where their length is free,
              chain mirrors 200 kg, junction mirrors couplers (0.99), far ends walls
  pfroute     pfres, then --route-steps of Adam on carrier power alone with tunings frozen (chain legs pushed to the
              3.5 MW limit, every power limit as a penalty), then the remaining steps on the true objective
Route steps count as full steps (a carrier solve costs less than a full evaluation), so every arm spends at most NC1's
budget. --local uses dfbench's UIFOProblem on the CPU instead of differometor_fast.

    python pf_sweep.py --topology-seed T --out runs-pf1/r4-c1.json [--local --n 32 --deep-top 8]
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s2ft_base as B  # noqa: E402
from init_sweep import CHECKPOINTS, adam_run  # noqa: E402
from nc_sweep import ARMS as NC1_ARMS, starts  # noqa: E402
from pf0_power_census import legs  # noqa: E402
from skeleton_moves import COUPLER_R, kind, make_grad_eval  # noqa: E402

ARMS = ('resonly', 'pfres', 'pfroute')
TUNING_SAT = 2e-6  # normalized distance of resonant tunings from the +-360 bounds
LIMIT_MW = 3.5


def leg_table(problem):
    """Legs present in this topology: (mirror A, mirror B, cell ends, carrier node of A's leg-facing port)."""
    names = problem._q_metadata[4]
    return [(a, b, ends, int(names[f'{a}.right.in'])) for a, b, ends in legs()
            if f'{a}.right.in' in names and f'{b}.right.in' in names]


def chains(problem, table):
    """Series chains of 2 or 3 legs: consecutive legs share a dbs cell, no cell is used twice as a junction."""
    dbs = {c for c, (k, _) in problem._centers.items() if k == 'directional_beamsplitter'}
    out, seen = [], set()

    def grow(seq, junctions):
        if len(seq) >= 2 and (tuple(seq[::-1]), tuple(junctions[::-1])) not in seen:
            seen.add((tuple(seq), tuple(junctions)))
            out.append((tuple(seq), tuple(junctions)))
        if len(seq) == 3:
            return
        for c in set(table[seq[-1]][2]) & dbs - set(junctions):
            for k, (_, _, ek, _) in enumerate(table):
                if k not in seq and c in ek:
                    grow(seq + [k], junctions + [c])
    for i in range(len(table)):
        grow([i], [])
    return out


def write_chain(x, chain, table, keys, lb, ub, margin):
    """Overwrite one bounded start vector with a chain's class values."""
    idx, junctions = chain
    hi = lb + (ub - lb) * (1.0 - margin)
    lo_m = {k: i for i, k in enumerate(keys)}
    for li in idx:
        a, b, _, _ = table[li]
        for i, k in enumerate(keys):
            if kind(k) == 'length' and (f'{a}_{b}' in k or f'{b}_{a}' in k):
                x[i] = hi[i]
        for m in (a, b):
            cell = m[2:] if len(m) == 4 else None
            junction = cell in junctions
            r = lo_m.get(f"'{m}'|'reflectivity'")
            if r is not None:
                x[r] = COUPLER_R if junction else hi[r]
            s = lo_m.get(f"'{m}sus'|'mass'")
            if s is not None:
                x[s] = hi[s]
    return x


def make_route_eval(problem, keys, bounds, table, chunk):
    """(z, w) -> (route loss, gradient); w weights each leg (1 for the start's chain legs)."""
    import jax, jax.numpy as jnp
    from dfbench.problems.base_problem import squashed_relu_penalty as pen
    from differometor.components import (DETECTOR_POWER_THRESHOLD as TD, HARD_SIDE_POWER_THRESHOLD as TH,
                                         SOFT_SIDE_POWER_THRESHOLD as TS)
    from differometor.simulate import simulate
    from differometor.utils import calculate_powers
    bj, nodes = jnp.asarray(bounds), jnp.asarray([t[3] for t in table])
    meta = problem._q_metadata

    def f(z, w):
        x = bj[0] + (bj[1] - bj[0]) * jax.nn.sigmoid(z)
        carrier = simulate(**{**problem._q_arrays, 'optimized_parameters': x})[0]
        p = jnp.abs(carrier.reshape(-1)[nodes]) ** 2 / 2.0 / (LIMIT_MW * 1e6)
        hard, soft, det = calculate_powers(carrier, *meta)
        penalty = (jnp.sum(pen(hard.squeeze(1), TH)) + jnp.sum(pen(soft.squeeze(1), TS))
                   + jnp.sum(pen(det.squeeze(1), TD)))
        return -jnp.sum(w * jnp.minimum(p, 0.99)) / jnp.sum(w) + penalty

    vg = jax.jit(jax.vmap(jax.value_and_grad(f)))

    def ev(z, W):
        n, pad = len(z), (-len(z)) % chunk
        zz, WW = (np.concatenate([q, np.repeat(q[-1:], pad, axis=0)]) if pad else q for q in (z, W))
        parts = [vg(jnp.asarray(zz[i:i + chunk]), jnp.asarray(WW[i:i + chunk])) for i in range(0, len(zz), chunk)]
        return (np.concatenate([np.asarray(q[0]) for q in parts])[:n],
                np.concatenate([np.asarray(q[1]) for q in parts])[:n].astype(np.float64))
    return ev


def route(z0, ev, W, steps, frozen):
    """Adam on the route loss; coordinates in `frozen` (the tunings) do not move."""
    z = np.array(z0, dtype=np.float64)
    m, v = np.zeros_like(z), np.zeros_like(z)
    for s in range(1, steps + 1):
        _, g = ev(z, W)
        g[:, frozen] = 0.0
        m, v, step = B.adam_direction(m, v, B.sanitize_grad(g), s)
        z -= B.audition_lr(s, steps) * step
    return z


def leg_power(problem, table, X):
    """Carrier power per leg in MW for bounded rows X (diagnostic)."""
    from differometor.simulate import simulate
    nodes = [t[3] for t in table]
    return np.array([np.abs(np.asarray(simulate(**{**problem._q_arrays, 'optimized_parameters': x})[0]).reshape(-1)
                            [nodes]) ** 2 / 2e6 for x in X])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topology-seed', type=int, required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--arms', default=','.join(ARMS)); ap.add_argument('--n', type=int, default=1184)
    ap.add_argument('--steps', type=int, default=300); ap.add_argument('--route-steps', type=int, default=100)
    ap.add_argument('--deep-top', type=int, default=64); ap.add_argument('--deep-steps', type=int, default=1500)
    ap.add_argument('--margin', type=float, default=0.02); ap.add_argument('--chunk', type=int, default=32)
    ap.add_argument('--seed', type=int, default=20261102); ap.add_argument('--local', action='store_true')
    ap.add_argument('--nc1-seed', type=int, default=20261031)  # NC1's seed: the same power starts as NC1, paired
    a = ap.parse_args()
    import jax
    jax.config.update('jax_enable_x64', True)
    if a.local:
        from dfbench.problems import UIFOProblem
        problem = UIFOProblem(size=3, n_frequencies=50, topology_seed=a.topology_seed)
        pairs, bounds = problem.optimization_pairs, np.asarray(problem.bounds, dtype=np.float64)
    else:
        import differometor_fast as dff
        obj = dff.make_fast_objective(a.topology_seed, kind='root', max_time=1e9)
        problem, pairs, bounds = obj._problem, obj.optimization_pairs, np.asarray(obj.bounds, dtype=np.float64)
    keys = [B.pair_key(p) for p in pairs]
    lb, ub = bounds[0], bounds[1]
    table = leg_table(problem)
    ch = chains(problem, table)
    X = starts('power', keys, lb, ub, a.n, np.random.default_rng([a.nc1_seed, a.topology_seed, NC1_ARMS.index('power')]),
               a.margin)
    rng = np.random.default_rng([a.seed, a.topology_seed])
    tun = np.array([kind(k) == 'tuning' for k in keys])
    X[:, tun] = np.where(rng.random((a.n, tun.sum())) < 0.5, 1.0, -1.0) * 360.0 * (1.0 - 2.0 * TUNING_SAT)
    Xc = X.copy()
    pick = rng.integers(len(ch), size=a.n) if ch else np.zeros(a.n, int)
    W = np.zeros((a.n, len(table)))
    for r in range(a.n):
        if ch:
            write_chain(Xc[r], ch[pick[r]], table, keys, lb, ub, a.margin)
            W[r, list(ch[pick[r]][0])] = 1.0
    grad_eval = make_grad_eval(problem, bounds, a.chunk)
    ev = make_route_eval(problem, keys, bounds, table, a.chunk)
    res = dict(schema='learn2design.pf-sweep.v1', topology_seed=a.topology_seed, target=problem.topology_string,
               args=vars(a), host=socket.gethostname(), job_id=os.environ.get('SLURM_JOB_ID'),
               devices=[str(d) for d in jax.devices()], legs=[t[:3] for t in table], chains=ch,
               chain_pick=pick.tolist(), code_sha256={f: hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in
                                                      ('pf_sweep.py', 'pf0_power_census.py', 'nc_sweep.py',
                                                       'init_sweep.py', 'skeleton_moves.py', 's2ft_base.py')},
               start_utc=dt.datetime.now(dt.timezone.utc).isoformat(), arms={})
    for arm in a.arms.split(','):
        t0 = time.time()
        z = B.bounded_to_z(X if arm == 'resonly' else Xc, lb, ub)
        r = a.route_steps if arm == 'pfroute' else 0
        if r:
            z = route(z, ev, W, r, tun)
        z_routed = lb + (ub - lb) * B.sigmoid(z)
        best, best_z, curve = adam_run(z, grad_eval, a.steps - r, set(CHECKPOINTS), offset=r)
        top = np.argsort(best, kind='stable')[:a.deep_top]
        _, dz, dcurve = adam_run(best_z[top], grad_eval, a.deep_steps - a.steps, set(CHECKPOINTS), offset=a.steps)
        order = np.argsort(dcurve[a.deep_steps], kind='stable')[:16]
        res['arms'][arm] = dict(seconds=time.time() - t0, top=top.tolist(), keys=keys,
                                curve={str(s): curve[s].tolist() for s in sorted(curve)},
                                deep_curve={str(s): dcurve[s].tolist() for s in sorted(dcurve)},
                                legs_mw_routed=leg_power(problem, table, z_routed[top]).round(4).tolist(),
                                legs_mw_routed_first64=leg_power(problem, table, z_routed[:64]).round(4).tolist(),
                                best16_merit=dcurve[a.deep_steps][order].tolist(),
                                best16_x=(lb + (ub - lb) * B.sigmoid(dz[order])).tolist())
        d = np.sort(dcurve[a.deep_steps])
        print(f'{res["target"]} {arm}: best@{a.steps} {best.min():.4f}, best@{a.deep_steps} {d[0]:.4f}, '
              f'{time.time() - t0:.0f}s', flush=True)
    res['finished_utc'] = dt.datetime.now(dt.timezone.utc).isoformat()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, 'x') as fh:
        json.dump(res, fh)


if __name__ == '__main__':
    main()
