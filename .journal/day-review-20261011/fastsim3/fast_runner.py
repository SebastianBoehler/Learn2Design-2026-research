"""Cluster task runner, ferranti/runner.py semantics, with a selectable evaluation core.

Same Objective construction and save tokens as ferranti/runner.py, same result.json schema
(task, topology_seed, optimizer_seed, best, curve, phase_log, eval_count, status,
best_bounded, ...) plus a ``core`` block.  Additions:

  --fast              swap the UIFOProblem evaluation core for fastsim v2 (--kind root = v2r)
                      before the Objective is built; without it the original differometor core.
  --eval-equivalent   record throughput: evals/s over the run and a pre-run micro-benchmark of
                      the batched value_and_grad_aux path (not logged, before the budget clock);
                      with --max-evals / --match-evals RESULT.json the run is capped at an eval
                      count (e.g. the eval_count of an original-core run) instead of only time.
  --self-check K      after the run, replay K logged batches (evenly spaced + the best one)
                      through the *other* core and record loss / feasibility agreement.

    python fast_runner.py --package PKG(.zip|dir) --topology-seed S --optimizer-seed O \
        --budget SECONDS --out DIR [--fast] [--eval-equivalent] [--self-check 8]
"""
import argparse, datetime as dt, hashlib, importlib.util, inspect, json, os, shutil, socket, sys, time, zipfile
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def sha_of(path):
    p = Path(path)
    if p.is_file():
        return hashlib.sha256(p.read_bytes()).hexdigest()
    h = hashlib.sha256()
    for f in sorted(q for q in p.rglob('*') if q.is_file() and '__pycache__' not in q.parts):
        h.update(str(f.relative_to(p)).encode()); h.update(f.read_bytes())
    return h.hexdigest()


def load_algorithm(pkg):
    sys.path.insert(0, str(pkg))
    spec = importlib.util.spec_from_file_location('submission', pkg / 'submission.py')
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    from dfbench import OptimizationAlgorithm
    cls = [c for _, c in inspect.getmembers(mod, inspect.isclass)
           if issubclass(c, OptimizationAlgorithm) and c is not OptimizationAlgorithm and c.__module__ == 'submission']
    assert len(cls) == 1, cls
    return cls[0]()


def microbench(problem, batch=8, reps=5):
    """evals/s of jit(vmap(value_and_grad(aux))) in z space on this problem's current core."""
    import jax, jax.numpy as jnp, numpy as np
    from differometor.utils import sigmoid_bounding
    b = jnp.asarray(problem.bounds)
    f = jax.jit(jax.vmap(jax.value_and_grad(lambda z: problem.objective_function_aux(sigmoid_bounding(z, b)), has_aux=True)))
    z = jnp.asarray(np.random.default_rng(0).normal(0, 2, (batch, problem.n_params)))
    t = time.perf_counter(); jax.block_until_ready(f(z)); compile_s = time.perf_counter() - t
    ts = []
    for _ in range(reps):
        t = time.perf_counter(); jax.block_until_ready(f(z)); ts.append(time.perf_counter() - t)
    ts.sort()
    return dict(batch=batch, first_call_s=compile_s, median_s=ts[len(ts) // 2], evals_per_s=batch / ts[len(ts) // 2])


def self_check(objective, other_problem, k, chunk=4):
    """Replay logged batches through other_problem.objective_function_aux (same space mapping),
    ``chunk`` rows per call (the original core at batch 32 does not fit an 80 GB H100)."""
    import jax, jax.numpy as jnp, numpy as np
    L, F, P = objective.loss_history, objective.is_feasible_history, objective.params_history
    idx = [i for i in range(len(L)) if L[i] is not None and F[i] is not None and np.ndim(P[i]) == 2]
    if not idx:
        return dict(n=0)
    best_i = min(idx, key=lambda i: float(np.nanmin(np.asarray(L[i], float))))
    pick = sorted(set([idx[int(j)] for j in np.linspace(0, len(idx) - 1, max(k - 1, 1))] + [best_i]))
    f = jax.jit(jax.vmap(other_problem.objective_function_aux))
    worst_rel, worst_abs, feas_mismatch, rows = 0.0, 0.0, 0, 0
    for i in pick:
        x = objective._map_unbounded_to_bounded_batched(jnp.asarray(P[i]))
        parts = [f(x[j:j + chunk]) for j in range(0, x.shape[0], chunk)]
        loss = np.concatenate([np.asarray(p[0], float) for p in parts])
        aux = dict(is_feasible=np.concatenate([np.asarray(p[1]['is_feasible'], bool) for p in parts]))
        l0, l1 = np.asarray(L[i], float), loss
        d = np.abs(l1 - l0)
        worst_abs = max(worst_abs, float(np.max(d)))
        worst_rel = max(worst_rel, float(np.max(d / np.maximum(np.abs(l0), 1e-300))))
        feas_mismatch += int(np.sum(np.asarray(aux['is_feasible'], bool) != np.asarray(F[i], bool)))
        rows += len(l0)
    return dict(n_batches=len(pick), n_rows=rows, loss_rel_max=worst_rel, loss_abs_max=worst_abs,
                feasible_mismatches=feas_mismatch, best_batch_included=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--package', required=True); ap.add_argument('--topology-seed', type=int, required=True)
    ap.add_argument('--optimizer-seed', type=int, required=True); ap.add_argument('--budget', type=float, required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--fast', action='store_true', help='fastsim v2 core instead of the original differometor core')
    ap.add_argument('--kind', default='root', choices=['root', 'sparse', 'dense', 'auto'])
    ap.add_argument('--carrier-refine', type=int, default=3, help='0 = differometor-identical carrier solve')
    ap.add_argument('--core-refine', type=int, default=2, help='refinement steps on the Schur-core solves (refine.py)')
    ap.add_argument('--eval-equivalent', action='store_true')
    ap.add_argument('--max-evals', type=int, default=None)
    ap.add_argument('--match-evals', default=None, help='result.json whose eval_count becomes --max-evals')
    ap.add_argument('--self-check', type=int, default=0)
    ap.add_argument('--core', default='vendor', choices=['vendor', 'dff'],
                    help="with --fast: 'vendor' = the Oct 17 fastobj core; 'dff' = the installed differometor_fast package")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if (out / 'result.json').exists():
        sys.exit('result.json exists; refusing to overwrite')
    pkg_src = Path(a.package); pkg = out / 'package'
    if pkg_src.is_dir():
        shutil.copytree(pkg_src, pkg, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__'))
    else:
        with zipfile.ZipFile(pkg_src) as z:
            z.extractall(pkg)
    if a.match_evals:
        a.max_evals = int(json.load(open(a.match_evals))['eval_count'])
    res = dict(schema='learn2design.ferranti-result.v1', task=out.name, topology_seed=a.topology_seed,
               optimizer_seed=a.optimizer_seed, budget=a.budget, max_evals=a.max_evals, host=socket.gethostname(),
               job_id=os.environ.get('SLURM_JOB_ID'), cluster=os.environ.get('SLURM_CLUSTER_NAME'),
               package_sha256=sha_of(pkg_src), worker_start_utc=now())
    import fastobj  # x64, vendor path
    import jax, numpy as np
    res['devices'] = [str(d) for d in jax.devices()]
    from dfbench import Objective
    from dfbench.problems import UIFOProblem
    algorithm = load_algorithm(pkg)
    res['objective_construct_start_utc'] = now()
    save = dict(save_batched_params_history=True, save=['is_feasible', 'batched_loss', 'batched_is_feasible'])
    if a.fast and a.core == 'dff':
        import differometor_fast as dff
        objective = dff.make_fast_objective(a.topology_seed, kind=a.kind, carrier_refine=a.carrier_refine,
                                            core_refine=a.core_refine, jit_vmaps=True, max_time=a.budget,
                                            max_evals=a.max_evals, verbose=0, **save)
        problem = objective._problem
        core = dict(fast=True, kind=a.kind, core='dff', differometor_fast_version=dff.__version__,
                    differometor_fast_path=os.path.dirname(dff.__file__),
                    differometor_fast_sha256=sha_of(Path(dff.__file__).parent), jit_vmaps=True)
    else:
        problem = UIFOProblem(size=3, topology_seed=a.topology_seed)
        core = dict(fast=bool(a.fast), kind=a.kind if a.fast else 'differometor',
                    fastsim_sources_sha256=sha_of(Path(HERE) / 'vendor'), fastobj_sha256=sha_of(Path(HERE) / 'fastobj.py'))
        if a.fast:
            core.update(fastobj.install_fast_core(problem, a.kind, carrier_refine=a.carrier_refine, core_refine=a.core_refine))
        objective = None
    if a.eval_equivalent:
        core['microbench'] = microbench(problem)
    res['core'] = core
    if objective is None:
        objective = Objective(problem, max_time=a.budget, max_evals=a.max_evals, verbose=0, **save)
    t0 = time.monotonic(); error = None
    try:
        algorithm.optimize(objective, random_seed=a.optimizer_seed)
    except BaseException as exc:
        error = exc
    res.update(wall_seconds=time.monotonic() - t0, objective_seconds_at_return=float(objective.time_elapsed),
               eval_count=int(objective.eval_count), log_call_count=int(objective.log_call_count),
               phase_log=list(getattr(algorithm, 'phase_log', [])), status='success' if error is None else 'failed')
    if a.eval_equivalent:
        res['evals_per_second'] = res['eval_count'] / max(res['objective_seconds_at_return'], 1e-9)
    t = np.asarray(objective.time_steps_history if hasattr(objective, 'time_steps_history') else objective.time_steps, float)
    L, F, P = objective.loss_history, objective.is_feasible_history, objective.params_history
    best, curve, best_raw = np.inf, [], None
    for i in range(min(len(t), len(L))):
        l = np.atleast_1d(np.asarray(L[i], float)); f = np.atleast_1d(np.asarray(F[i], bool)) if F[i] is not None else None
        if f is None or len(f) != len(l):
            continue
        ok = f & np.isfinite(l)
        if ok.any():
            k = int(np.argmin(np.where(ok, l, np.inf)))
            if l[k] < best:
                best = float(l[k]); curve.append([float(t[i]), best])
                p = np.asarray(P[i], float); best_raw = p[k] if p.ndim == 2 else p
    res['best'] = None if not np.isfinite(best) else best
    res['curve'] = curve
    if best_raw is not None:
        import jax.numpy as jnp
        res['best_bounded'] = np.asarray(objective._map_unbounded_to_bounded(jnp.asarray(best_raw))).tolist()
    if error is not None:
        res['error'] = f'{type(error).__name__}: {error}'
    elif not curve:
        res.update(status='failed', error='no finite feasible evaluation')
    if a.self_check and error is None:
        other = UIFOProblem(size=3, topology_seed=a.topology_seed)
        if not a.fast:
            fastobj.install_fast_core(other, a.kind, carrier_refine=a.carrier_refine, core_refine=a.core_refine)
        try:
            res['self_check'] = dict(other_core='differometor' if a.fast else f'fastsim:{a.kind}',
                                     **self_check(objective, other, a.self_check))
        except Exception as exc:
            res['self_check'] = dict(error=f'{type(exc).__name__}: {exc}'[:500])
    res['finished_utc'] = now()
    with open(out / 'result.json', 'x') as fh:
        json.dump(res, fh)
    print(json.dumps({k: res.get(k) for k in ('status', 'best', 'eval_count', 'wall_seconds', 'devices', 'evals_per_second', 'self_check')}))
    if error is not None:
        raise error


if __name__ == '__main__':
    main()
