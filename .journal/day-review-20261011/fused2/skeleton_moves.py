"""DM1 (Oct 30): do discrete skeleton moves deepen our deepest designs beyond equal-cost continuous search?

Deep designs sit almost entirely on bounds (walls/open mirrors, 10 g/200 kg masses, 0.1 m/4 km spaces, 0/200 W
lasers), where the sigmoid chart has no gradient, so Adam cannot change the skeleton. Per round, from the current
incumbent (z space as S2fT, fast core):
  moves    every single flip of one discrete element (mirror wall/open/coupler 0.99, mass, length, laser power,
           squeezer 0/10 dB), each followed by --steps Adam steps on all coordinates;
  control  equal-cost polish: the same number of rows from tiny z noise on the incumbent (--sigma), same Adam.
Each arm keeps its own incumbent and accepts its best improving row (greedy, --rounds rounds). Rows go to a JSONL
file after every round.

    python skeleton_moves.py --design data/r4-dff-20261029/r4fr3dff-c10/result.json --out runs-dm1/r4-c10.jsonl
    python skeleton_moves.py --designs-jsonl data/designs_r3.jsonl --topology-seed T --out ...  (best stored row)
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s2ft_base as B  # noqa: E402

CLASS_VALUES = dict(mass=(0.01, 200.0), length=(0.1, 4000.0), power=(0.0, 200.0), db=(0.0, 10.0))
COUPLER_R = 0.99


def kind(key):
    t = B.property_token(key)
    if t in ('reflectivity', 'tuning', 'angle') or t in CLASS_VALUES:
        return t
    return 'length' if 'length' in t else t


def moves(x, keys, lb, ub):
    """[(description, new bounded vector)] for every single discrete flip."""
    out = []
    for i, k in enumerate(keys):
        c, v = kind(k), x[i]
        if c == 'reflectivity':
            u = (v - lb[i]) / (ub[i] - lb[i])
            targets = [('wall', ub[i]), ('open', lb[i]), ('coupler', COUPLER_R)]
            targets = [t for t in targets if not (t[0] == 'wall' and u > 0.999) and not (t[0] == 'open' and u < 1e-3)
                       and not (t[0] == 'coupler' and 1e-3 <= u <= 0.999)]
        elif c in CLASS_VALUES:
            lo, hi = CLASS_VALUES[c]
            mid = (v - lo) / (hi - lo)
            targets = [('hi', hi)] if mid < 0.5 else [('lo', lo)]
        else:
            continue
        for name, val in targets:
            y = x.copy()
            y[i] = np.clip(val, lb[i], ub[i])
            out.append((f'{k}:{name}', y))
    return out


def adam(z0, grad_eval, steps, lr0, lr1):
    z = np.array(z0, dtype=np.float64)
    m, v = np.zeros_like(z), np.zeros_like(z)
    best, best_z = np.full(len(z), np.inf), z.copy()
    for s in range(1, steps + 2):
        merits, grads = grad_eval(z)
        better = merits < best
        best[better], best_z[better] = merits[better], z[better]
        if s > steps:
            break
        m, v, step = B.adam_direction(m, v, B.sanitize_grad(grads), s)
        z -= (lr0 + (lr1 - lr0) * (s - 1) / max(steps - 1, 1)) * step
    return best, best_z


def make_grad_eval(problem, bounds, chunk):
    import jax, jax.numpy as jnp
    bj = jnp.asarray(bounds)

    def f(z):
        loss, aux = problem.objective_function_aux(bj[0] + (bj[1] - bj[0]) * jax.nn.sigmoid(z))
        return loss, (aux['is_feasible'], aux['penalty'])

    vg = jax.jit(jax.vmap(jax.value_and_grad(f, has_aux=True)))

    def grad_eval(z):
        n, pad = len(z), (-len(z)) % chunk
        zz = np.concatenate([z, np.repeat(z[-1:], pad, axis=0)]) if pad else z
        parts = []
        for i in range(0, len(zz), chunk):
            (loss, (feas, pen)), g = vg(jnp.asarray(zz[i:i + chunk]))
            parts.append((np.asarray(loss), np.asarray(feas), np.asarray(pen), np.asarray(g)))
        loss, feas, pen, g = (np.concatenate([p[k] for p in parts])[:n] for k in range(4))
        return B.merit(loss, feas.astype(bool), pen), g.astype(np.float64)
    return grad_eval


def load_design(a):
    if a.design:
        d = json.loads(Path(a.design).read_text())
        return int(d['topology_seed']), np.asarray(d['best_bounded'], float), float(d['best']), a.design
    rows = [json.loads(l) for l in Path(a.designs_jsonl).read_text().splitlines() if l.strip()]
    rows = [r for r in rows if int(r['topology_seed']) == a.topology_seed and r.get('best_bounded')]
    r = min(rows, key=lambda r: r['best'])
    return a.topology_seed, np.asarray(r['best_bounded'], float), float(r['best']), r.get('src')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--design'); ap.add_argument('--designs-jsonl'); ap.add_argument('--topology-seed', type=int)
    ap.add_argument('--out', required=True); ap.add_argument('--rounds', type=int, default=6)
    ap.add_argument('--steps', type=int, default=300); ap.add_argument('--lr0', type=float, default=0.05)
    ap.add_argument('--lr1', type=float, default=0.005); ap.add_argument('--sigma', type=float, default=1e-5)
    ap.add_argument('--chunk', type=int, default=32); ap.add_argument('--max-moves', type=int, default=None)
    ap.add_argument('--seed', type=int, default=20261030)
    a = ap.parse_args()
    import jax
    jax.config.update('jax_enable_x64', True)
    import differometor_fast as dff
    topo, x0, stored, src = load_design(a)
    obj = dff.make_fast_objective(topo, kind='root', max_time=1e9)
    keys = [B.pair_key(p) for p in obj.optimization_pairs]
    bounds = np.asarray(obj.bounds, dtype=np.float64)
    lb, ub = bounds[0], bounds[1]
    grad_eval = make_grad_eval(obj._problem, bounds, a.chunk)
    rng = np.random.default_rng(a.seed)
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    fh = open(out, 'x')

    def emit(row):
        fh.write(json.dumps(row) + '\n'); fh.flush(); os.fsync(fh.fileno())

    z_start = B.bounded_to_z(x0, lb, ub)
    m0 = float(grad_eval(z_start[None])[0][0])
    emit(dict(kind='header', topology_seed=topo, source=src, stored_loss=stored, start_merit=m0, n_params=len(keys),
              args=vars(a), host=socket.gethostname(), job_id=os.environ.get('SLURM_JOB_ID'),
              devices=[str(d) for d in jax.devices()], code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              start_utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    inc = dict(moves=(z_start, m0), control=(z_start, m0))
    for r in range(a.rounds):
        for arm in ('moves', 'control'):
            z, m = inc[arm]
            x = lb + (ub - lb) * B.sigmoid(z)
            if arm == 'moves':
                mv = moves(x, keys, lb, ub)[:a.max_moves]
                names, Z = [d for d, _ in mv], np.array([B.bounded_to_z(y, lb, ub) for _, y in mv])
                n_rows = len(Z)
            else:
                Z = z[None] + a.sigma * rng.standard_normal((n_rows, len(z)))
                names = [f'noise{j}' for j in range(n_rows)]
            t0 = time.time()
            best, best_z = adam(Z, grad_eval, a.steps, a.lr0, a.lr1)
            order = np.argsort(best, kind='stable')
            j = int(order[0])
            accepted = bool(best[j] < m - 1e-6)
            if accepted:
                inc[arm] = (best_z[j], float(best[j]))
            emit(dict(kind='round', round=r, arm=arm, rows=len(Z), seconds=time.time() - t0, incumbent_before=m,
                      best=float(best[j]), best_move=names[j], accepted=accepted,
                      top=[(names[i], float(best[i])) for i in order[:10]],
                      improving=int(np.sum(best < m - 1e-6))))
            print(f'round {r} {arm}: {m:.4f} -> {best[j]:.4f} ({names[j]}), {np.sum(best < m - 1e-6)} improving, '
                  f'{time.time() - t0:.0f}s', flush=True)
    emit(dict(kind='final', moves=inc['moves'][1], control=inc['control'][1],
              moves_x=(lb + (ub - lb) * B.sigmoid(inc['moves'][0])).tolist(),
              control_x=(lb + (ub - lb) * B.sigmoid(inc['control'][0])).tolist(),
              finished_utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    fh.close()


if __name__ == '__main__':
    main()
