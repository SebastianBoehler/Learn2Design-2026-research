"""DM2 (Oct 30): do joint block rebuilds deepen our deepest designs where single flips (DM1) did not?

Per round, from each arm's incumbent (z space as S2fT, fast core), --rows rows, each followed by --steps Adam steps
on all coordinates; each arm keeps its own incumbent and accepts its best improving row (greedy, --rounds rounds):
  random      one unit (interior cell or boundary port, cells.py) gets uniform random values on all keys touching
              it (its own mirrors, masses, powers and attached spaces); --rows / 21 draws per unit
  transplant  one unit takes the own values of a same-type unit from another deep design (data/deep20.json,
              target topology excluded), nearest position first, then random among the rest
  control     equal-cost polish: tiny z noise (--sigma) on the incumbent
Rows go to a JSONL file after every round.

    python block_moves.py --design data/r4-dff-20261029/r4fr3dff-c10/result.json --out runs-dm2/r4-c10.jsonl
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cells  # noqa: E402
import s2ft_base as B  # noqa: E402
from skeleton_moves import adam, load_design, make_grad_eval  # noqa: E402

ARMS = ('random', 'transplant', 'control')


def random_rows(z, keys, rng, n):
    bl = sorted(cells.blocks(keys).items())
    out, names = [], []
    for j in range(n):
        u, idx = bl[j % len(bl)]
        y = z.copy()
        y[idx] = B.logit_clip(rng.random(len(idx)))
        out.append(y); names.append(f'random:{u[0]}{u[1]}')
    return out, names


def transplant_rows(z, keys, lb, ub, target_topology, donors, rng, n):
    own = cells.own_keys(keys)
    tt = cells.unit_types(target_topology)
    pairs = []  # (target unit, donor index, donor unit, distance)
    for u, t in tt.items():
        if u not in own:
            continue
        for di, d in enumerate(donors):
            for v, s in cells.unit_types(d['topology']).items():
                if v[0] == u[0] and s == t:
                    pairs.append((u, di, v, cells.manhattan(u[1], v[1])))
    near = sorted(pairs, key=lambda p: (p[3], p[0], p[1], p[2]))
    rng.shuffle(pairs)
    chosen, seen = [], set()
    for p in near[:n // 2] + pairs:  # half nearest-position matches, the rest random
        if len(chosen) == n:
            break
        if (p[0], p[1], p[2]) not in seen:
            seen.add((p[0], p[1], p[2])); chosen.append(p)
    x0 = lb + (ub - lb) * B.sigmoid(z)
    out, names = [], []
    for u, di, v, _ in chosen:
        x = x0.copy()
        if cells.copy_unit(x, keys, own, u, donors[di]['kv'], v, lb, ub):
            out.append(B.bounded_to_z(x, lb, ub)); names.append(f'transplant:{u[0]}{u[1]}<-{donors[di]["topology_seed"]}:{v[1]}')
    return out, names


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--design'); ap.add_argument('--designs-jsonl'); ap.add_argument('--topology-seed', type=int)
    ap.add_argument('--donors', default='data/deep20.json'); ap.add_argument('--out', required=True)
    ap.add_argument('--rounds', type=int, default=4); ap.add_argument('--rows', type=int, default=168)
    ap.add_argument('--steps', type=int, default=600); ap.add_argument('--lr0', type=float, default=0.05)
    ap.add_argument('--lr1', type=float, default=0.005); ap.add_argument('--sigma', type=float, default=1e-5)
    ap.add_argument('--chunk', type=int, default=32); ap.add_argument('--seed', type=int, default=20261030)
    a = ap.parse_args()
    import jax
    jax.config.update('jax_enable_x64', True)
    import differometor_fast as dff
    topo, x0, stored, src = load_design(a)
    obj = dff.make_fast_objective(topo, kind='root', max_time=1e9)
    target = str(obj.problem_spec['params']['topology'])
    keys = [B.pair_key(p) for p in obj.optimization_pairs]
    bounds = np.asarray(obj.bounds, dtype=np.float64)
    lb, ub = bounds[0], bounds[1]
    grad_eval = make_grad_eval(obj._problem, bounds, a.chunk)
    donors = [e for e in json.loads(Path(a.donors).read_text())['entries'] if e['topology'] not in B.own_orbit(target)]
    rng = np.random.default_rng(a.seed)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    fh = open(Path(a.out), 'x')

    def emit(row):
        fh.write(json.dumps(row) + '\n'); fh.flush(); os.fsync(fh.fileno())

    z_start = B.bounded_to_z(x0, lb, ub)
    m0 = float(grad_eval(z_start[None])[0][0])
    emit(dict(kind='header', topology_seed=topo, topology=target, source=src, stored_loss=stored, start_merit=m0,
              n_params=len(keys), n_donors=len(donors), args=vars(a), host=socket.gethostname(),
              job_id=os.environ.get('SLURM_JOB_ID'), devices=[str(d) for d in jax.devices()],
              code_sha256={f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
                           for f in ('block_moves.py', 'cells.py', 'skeleton_moves.py', a.donors)},
              start_utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    inc = {arm: (z_start, m0) for arm in ARMS}
    for r in range(a.rounds):
        for arm in ARMS:
            z, m = inc[arm]
            if arm == 'random':
                Z, names = random_rows(z, keys, rng, a.rows)
            elif arm == 'transplant':
                Z, names = transplant_rows(z, keys, lb, ub, target, donors, rng, a.rows)
            else:
                Z = list(z[None] + a.sigma * rng.standard_normal((a.rows, len(z))))
                names = [f'noise{j}' for j in range(a.rows)]
            t0 = time.time()
            best, best_z = adam(np.array(Z), grad_eval, a.steps, a.lr0, a.lr1)
            order = np.argsort(best, kind='stable')
            j = int(order[0])
            accepted = bool(best[j] < m - 1e-6)
            if accepted:
                inc[arm] = (best_z[j], float(best[j]))
            emit(dict(kind='round', round=r, arm=arm, rows=len(Z), seconds=time.time() - t0, incumbent_before=m,
                      best=float(best[j]), best_move=names[j], accepted=accepted, improving=int(np.sum(best < m - 1e-6)),
                      top=[(names[i], float(best[i])) for i in order[:10]],
                      quantiles=[float(q) for q in np.quantile(best[np.isfinite(best)], (0.1, 0.5, 0.9))]
                      if np.isfinite(best).any() else None))
            print(f'round {r} {arm}: {m:.4f} -> {best[j]:.4f} ({names[j]}), {np.sum(best < m - 1e-6)} improving, '
                  f'{time.time() - t0:.0f}s', flush=True)
    emit(dict(kind='final', **{arm: inc[arm][1] for arm in ARMS},
              **{f'{arm}_x': (lb + (ub - lb) * B.sigmoid(inc[arm][0])).tolist() for arm in ARMS},
              finished_utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    fh.close()


if __name__ == '__main__':
    main()
