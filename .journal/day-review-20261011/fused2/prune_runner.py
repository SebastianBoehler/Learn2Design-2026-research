"""Cluster task runner: optimise a *pruned* UIFO problem (prune.Pruned) from warm-start designs.

Research tool, not a submission path: pruned designs are outside the competition template (merged mirrors
have loss 0; pruned components carry no power limit). Plain differometor core (GPU or CPU), batched Adam in
sigmoid z-space: M lineages = the best distinct warm starts plus noisy copies, LR --lr-start -> --lr-end
(geometric over the wall budget). result.json follows fused_runner.py (status, best, best_bounded, curve,
start_best, eval_count, evaluations_total, wall_seconds, devices, evals_per_second) plus `prune`
(sets, mechanism switches, inputs) and `template_check` (best x re-scored on the unpruned template).

    PYTHONPATH=<fused2> python prune_runner.py --topology-seed S --designs d.jsonl --budget SECONDS --out DIR \
        [--prune merge-transparent|none] [--dump m1,m2] [--merge m3] [--no-optics] [--no-constraints]
"""
import argparse, hashlib, json, os, socket, sys, time
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fused_runner import now, sha_files  # noqa: E402
from polish_runner import load_designs  # noqa: E402

SOURCES = ('prune.py', 'prune_runner.py')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topology-seed', type=int, required=True); ap.add_argument('--designs', required=True)
    ap.add_argument('--budget', type=float, required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--optimizer-seed', type=int, default=0)
    ap.add_argument('--prune', default='merge-transparent', choices=['merge-transparent', 'none'])
    ap.add_argument('--tol', type=float, default=1e-11,
                    help='merge components with reflectivity <= tol (floor 1e-12; R ~1e-9 can be a functional weak coupling)')
    ap.add_argument('--merge', default='', help='extra comma-separated components to merge')
    ap.add_argument('--dump', default='', help='comma-separated components to dump (absorb)')
    ap.add_argument('--no-optics', action='store_true', help='constraint lifting only')
    ap.add_argument('--no-constraints', action='store_true', help='optics/loss removal only')
    ap.add_argument('--lineages', type=int, default=8); ap.add_argument('--noise', type=float, default=0.05)
    ap.add_argument('--lr-start', type=float, default=0.01); ap.add_argument('--lr-end', type=float, default=0.0005)
    ap.add_argument('--max-steps', type=int, default=None); ap.add_argument('--x64', action='store_true')
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if (out / 'result.json').exists():
        sys.exit('result.json exists; refusing to overwrite')
    designs = load_designs(a.designs, a.topology_seed)
    if not designs:
        sys.exit(f'no designs for topology {a.topology_seed} in {a.designs}')
    designs.sort(key=lambda r: float('inf') if r.get('best') is None else float(r['best']))
    import jax
    if a.x64:
        jax.config.update('jax_enable_x64', True)
    import jax.numpy as jnp
    import numpy as np
    from dfbench.problems import UIFOProblem
    from prune import Pruned, transparent_set
    t0, start_utc = time.monotonic(), now()
    p = UIFOProblem(size=3, topology_seed=a.topology_seed)
    lo, hi = np.asarray(p.bounds[0], float), np.asarray(p.bounds[1], float)
    xs = [np.clip(np.asarray(r['best_bounded'], float), lo, hi) for r in designs]
    merge = set(transparent_set(p, xs[0], a.tol)) if a.prune == 'merge-transparent' else set()
    merge |= {n for n in a.merge.split(',') if n}
    dump = sorted({n for n in a.dump.split(',') if n}); merge = sorted(merge - set(dump))
    pp = Pruned(p, merge=merge, dump=dump, optics=not a.no_optics, constraints=not a.no_constraints)
    res = dict(schema='learn2design.ferranti-result.v1', task=out.name, topology_seed=a.topology_seed,
               optimizer_seed=a.optimizer_seed, budget=a.budget, host=socket.gethostname(),
               job_id=os.environ.get('SLURM_JOB_ID'), cluster=os.environ.get('SLURM_CLUSTER_NAME'),
               optimizer='prune-adam', package_sha256=sha_files(SOURCES), competition_valid=False,
               devices=[str(d) for d in jax.devices()], worker_start_utc=start_utc,
               prune=dict(merge=merge, dump=dump, optics=not a.no_optics, constraints=not a.no_constraints,
                          tol=a.tol, mode=a.prune, lineages=a.lineages, noise=a.noise, lr_start=a.lr_start,
                          lr_end=a.lr_end, x64=a.x64, designs_path=os.path.abspath(a.designs),
                          designs_sha256=hashlib.sha256(Path(a.designs).read_bytes()).hexdigest(),
                          n_designs=len(designs), input_best=[r.get('best') for r in designs[:16]]))
    jlo, jhi = jnp.asarray(lo), jnp.asarray(hi)

    def to_z(x):
        u = np.clip((x - lo) / (hi - lo), 1e-12, 1 - 1e-12)
        return np.log(u) - np.log1p(-u)

    def f(z):
        loss, aux = pp.objective_function_aux(jlo + (jhi - jlo) * jax.nn.sigmoid(z))
        return loss, aux['is_feasible']
    vg = jax.jit(jax.vmap(jax.value_and_grad(f, has_aux=True)))
    rng = np.random.default_rng(a.optimizer_seed)
    z0 = [to_z(x) for x in xs[:a.lineages]]
    while len(z0) < a.lineages:
        z0.append(to_z(xs[len(z0) % len(xs)]) + a.noise * rng.standard_normal(len(lo)))
    z = jnp.asarray(np.stack(z0)); m = v = jnp.zeros_like(z)
    best, best_z, curve, steps, error, start_best = np.inf, None, [], 0, None, None
    t_opt = time.monotonic()
    try:
        while True:
            (loss, feas), g = vg(z)
            loss, feas = np.asarray(loss), np.asarray(feas, bool)
            ok = feas & np.isfinite(loss)
            if steps == 0:  # first call includes jit compilation: the wall budget starts after it
                start_best = float(loss[ok].min()) if ok.any() else None
                res['compile_seconds'], t_opt = time.monotonic() - t_opt, time.monotonic()
            if ok.any() and loss[ok].min() < best:
                k = int(np.argmin(np.where(ok, loss, np.inf)))
                best, best_z = float(loss[k]), np.asarray(z[k])
                curve.append([time.monotonic() - t_opt, best])
            frac = min((time.monotonic() - t_opt) / a.budget, 1.0)
            if frac >= 1.0 or (a.max_steps is not None and steps >= a.max_steps):
                break
            steps += 1
            lr = a.lr_start * (a.lr_end / a.lr_start) ** frac
            g = jnp.nan_to_num(g)
            m = 0.9 * m + 0.1 * g
            v = 0.999 * v + 0.001 * g ** 2
            z = z - lr * (m / (1 - 0.9 ** steps)) / (jnp.sqrt(v / (1 - 0.999 ** steps)) + 1e-8)
    except BaseException as exc:
        error = exc
    wall = time.monotonic() - t0
    evals = (steps + 1) * a.lineages
    res.update(status='success' if error is None and best_z is not None else 'failed', start_best=start_best,
               best=None if best_z is None else best, curve=curve, steps=steps, eval_count=evals,
               evaluations_total=evals, wall_seconds=wall,
               evals_per_second=evals / max(time.monotonic() - t_opt, 1e-9))
    if best_z is not None:
        bx = lo + (hi - lo) / (1 + np.exp(-best_z))
        res['best_bounded'] = bx.tolist()
        tl, taux = UIFOProblem(size=3, topology_seed=a.topology_seed).objective_function_aux(jnp.asarray(bx))
        res['template_check'] = dict(loss=float(tl), sensitivity_loss=float(taux['sensitivity_loss']),
                                     feasible=bool(taux['is_feasible']))
    if error is not None:
        res['error'] = f'{type(error).__name__}: {error}'
    res['finished_utc'] = now()
    with open(out / 'result.json', 'x') as fh:
        json.dump(res, fh)
    print(json.dumps({k: res.get(k) for k in ('status', 'best', 'start_best', 'steps', 'eval_count', 'wall_seconds',
                                              'devices', 'evals_per_second', 'template_check')}))
    if error is not None:
        raise error


if __name__ == '__main__':
    main()
