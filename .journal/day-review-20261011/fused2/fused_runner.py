"""Cluster task runner for the S2fTX research optimiser on the differometor-fast core.

Mirrors .journal/day-review-20261011/fastsim3/fast_runner.py (same CLI minus --package, same
result.json schema: task, topology_seed, optimizer_seed, best, curve, phase_log, eval_count,
status, best_bounded, evals_per_second, core, ...). The Objective is
differometor_fast.make_fast_objective(..., jit_vmaps=True); s2ftx is imported from this
directory. Extra flags: --k-steps (fused Adam steps per dispatch), --commit-rows, and the fused2
research knobs --commit-start, --chart, --lr-final, --tail-lr-end (defaults = S2fTX; README.md).

eval_count is the Objective's logged count; S2fTX's fused steps are not logged per step, so
evaluations_total = eval_count + fused_evals and evals_per_second uses evaluations_total.

    PYTHONPATH=<differometor-fast>/src python fused_runner.py --topology-seed S \
        --optimizer-seed O --budget SECONDS --out DIR [--k-steps 32] [--commit-rows 4]
        [--commit-start 0.42] [--chart [--chart-index mirrors]] [--lr-final 0.02] [--tail-lr-end 0.002]
        [--library lib.json]   (donor library; default assets/endpoint_library.json)
        [--band post_merger]  (GraviTune band objective; needs differometor-fast with the band registry)
        [--power-margin 0.5]   (robust track: every logged design is feasible at half the power limits)
        [--start-sampler physics|structure --screen-scale 16 --natives 200 --dedup mlsl --deflate
         --allow-own-topology --dump-top 32]   (zero-shot arms, zs_cli.py; defaults = S2fTX)
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, time
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zs_cli  # noqa: E402
SOURCES = ('s2ftx.py', 'fused_kernel.py', 'chart.py', 's2ft_base.py', 'assets/endpoint_library.json')


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def sha_files(paths):
    h = hashlib.sha256()
    for p in paths:
        h.update(p.encode()); h.update((Path(HERE) / p).read_bytes())
    return h.hexdigest()


def microbench(problem, batch=8, reps=5):
    """evals/s of jit(vmap(value_and_grad(aux))) in z space on this problem's core."""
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
    """Replay logged batches through other_problem.objective_function_aux (same space mapping)."""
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
        feas = np.concatenate([np.asarray(p[1]['is_feasible'], bool) for p in parts])
        l0 = np.asarray(L[i], float); d = np.abs(loss - l0)
        worst_abs = max(worst_abs, float(np.max(d)))
        worst_rel = max(worst_rel, float(np.max(d / np.maximum(np.abs(l0), 1e-300))))
        feas_mismatch += int(np.sum(feas != np.asarray(F[i], bool))); rows += len(l0)
    return dict(n_batches=len(pick), n_rows=rows, loss_rel_max=worst_rel, loss_abs_max=worst_abs,
                feasible_mismatches=feas_mismatch, best_batch_included=True)


def build_parser():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topology-seed', type=int, required=True); ap.add_argument('--optimizer-seed', type=int, required=True)
    ap.add_argument('--budget', type=float, required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--fast', action='store_true', help='accepted for CLI parity; the core is always differometor-fast')
    ap.add_argument('--kind', default='root', choices=['root', 'dense', 'auto'])
    ap.add_argument('--engine', default='v1', help='differometor-fast engine; v1 is the exact default')
    ap.add_argument('--carrier-refine', type=int, default=3); ap.add_argument('--core-refine', type=int, default=2)
    ap.add_argument('--eval-equivalent', action='store_true')
    ap.add_argument('--max-evals', type=int, default=None, help='counts logged + fused evaluations')
    ap.add_argument('--match-evals', default=None, help='result.json whose eval_count becomes --max-evals')
    ap.add_argument('--self-check', type=int, default=0)
    ap.add_argument('--k-steps', type=int, default=32); ap.add_argument('--commit-rows', type=int, default=4)
    ap.add_argument('--commit-start', type=float, default=None, help='first commit check (S2fT: 0.33)')
    ap.add_argument('--chart', action='store_true', help="S2fTC's mirror-tuning chart (pre-commit + fused)")
    ap.add_argument('--chart-index', default='s2ftc', choices=['s2ftc', 'mirrors'],
                    help="s2ftc = S2fTC's set (incl. the non-periodic BHBS tuning); mirrors = mirrors only")
    ap.add_argument('--lr-final', type=float, default=None, help='main schedule end LR (S2fT: 0.02)')
    ap.add_argument('--tail-lr-end', type=float, default=None, help="annealing clone's end LR (S2fT: 0.002)")
    ap.add_argument('--library', default=None, help='donor library JSON (default: assets/endpoint_library.json)')
    ap.add_argument('--band', default=None,
                    help='GraviTune frequency band for the objective (differometor-fast >= 6025ae7); default: dfbench broadband')
    ap.add_argument('--power-margin', type=float, default=None,
                    help='scale the hard/soft/detector power limits by this factor for the whole run (< 1: robust '
                         'track; > 1: power-scaling study, designs then exceed the real limits)')
    zs_cli.add_args(ap)  # zero-shot arms (Oct 23); defaults = S2fTX, see zs_cli.py
    return ap


def main():
    a = build_parser().parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if (out / 'result.json').exists():
        sys.exit('result.json exists; refusing to overwrite')
    if a.match_evals:
        a.max_evals = int(json.load(open(a.match_evals))['eval_count'])
    res = dict(schema='learn2design.ferranti-result.v1', task=out.name, topology_seed=a.topology_seed,
               optimizer_seed=a.optimizer_seed, budget=a.budget, max_evals=a.max_evals, host=socket.gethostname(),
               job_id=os.environ.get('SLURM_JOB_ID'), cluster=os.environ.get('SLURM_CLUSTER_NAME'),
               optimizer='s2ftx', k_steps=a.k_steps, commit_rows=a.commit_rows, commit_start=a.commit_start,
               chart=a.chart, chart_index=a.chart_index if a.chart else None, lr_final=a.lr_final, tail_lr_end=a.tail_lr_end,
               band=a.band,
               package_sha256=sha_files(SOURCES), worker_start_utc=now())
    import jax, numpy as np
    import differometor_fast as dff
    import s2ft_base
    from s2ftx import S2fTX
    if a.library:
        s2ft_base.LIBRARY_PATH = Path(a.library).resolve()
    if a.power_margin is not None:
        import dfbench.problems.base_problem as bp
        if not 0 < a.power_margin <= 100:
            sys.exit('--power-margin must be in (0, 100]')
        for name in ('HARD_SIDE_POWER_THRESHOLD', 'SOFT_SIDE_POWER_THRESHOLD', 'DETECTOR_POWER_THRESHOLD'):
            setattr(bp, name, getattr(bp, name) * a.power_margin)
        res['power_margin'] = dict(factor=a.power_margin, hard=bp.HARD_SIDE_POWER_THRESHOLD,
                                   soft=bp.SOFT_SIDE_POWER_THRESHOLD, detector=bp.DETECTOR_POWER_THRESHOLD)
    lib_bytes = Path(s2ft_base.LIBRARY_PATH).read_bytes()
    res['library'] = dict(path=str(s2ft_base.LIBRARY_PATH), sha256=hashlib.sha256(lib_bytes).hexdigest(),
                          entries=len(json.loads(lib_bytes)['entries']))
    res['devices'] = [str(d) for d in jax.devices()]
    algorithm, zs = zs_cli.make_algorithm(a, dict(
        k_steps=a.k_steps, commit_rows_x=a.commit_rows, commit_start=a.commit_start, chart=a.chart,
        lr_final=a.lr_final, tail_lr_end=a.tail_lr_end, chart_index=a.chart_index))
    if zs is not None:
        res['optimizer'], res['zero_shot'] = 's2ftx-zero-shot', zs
    res['commit_checks'] = list(algorithm.commit_checks)
    res['objective_construct_start_utc'] = now()
    objective = dff.make_fast_objective(
        a.topology_seed, kind=a.kind, carrier_refine=a.carrier_refine, core_refine=a.core_refine, engine=a.engine,
        jit_vmaps=True, max_time=a.budget, **({'band': a.band} if a.band else {}), max_evals=a.max_evals, verbose=0,
        save_batched_params_history=True, save=['is_feasible', 'batched_loss', 'batched_is_feasible'])
    problem = objective._problem
    core = dict(fast=True, kind=a.kind, engine=a.engine, differometor_fast_version=dff.__version__,
                differometor_fast_path=os.path.dirname(dff.__file__), jit_vmaps=True,
                fast_info={k: str(v) for k, v in getattr(problem, '_fast_info', {}).items()})
    if a.eval_equivalent:
        core['microbench'] = microbench(problem)
    res['core'] = core
    t0 = time.monotonic(); error = None
    try:
        algorithm.optimize(objective, random_seed=a.optimizer_seed)
    except BaseException as exc:
        error = exc
    finish(res, objective, algorithm, error, t0, a, out)


def finish(res, objective, algorithm, error, t0, a, out):
    """Fill the result.json fields after optimize, write it (exclusive create) and re-raise errors."""
    import numpy as np
    stats = dict(algorithm.stats)
    res.update(wall_seconds=time.monotonic() - t0, objective_seconds_at_return=float(objective.time_elapsed),
               eval_count=int(objective.eval_count), log_call_count=int(objective.log_call_count),
               phase_log=list(algorithm.phase_log), status='success' if error is None else 'failed', s2ftx=stats)
    res['evaluations_total'] = res['eval_count'] + int(stats.get('fused_evals', 0))
    res['evals_per_second'] = res['evaluations_total'] / max(res['objective_seconds_at_return'], 1e-9)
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
        from dfbench.problems.uifo.uifo_problem import UIFOProblem
        other = UIFOProblem(size=3, topology_seed=a.topology_seed)
        try:
            res['self_check'] = dict(other_core='differometor', **self_check(objective, other, a.self_check))
        except Exception as exc:
            res['self_check'] = dict(error=f'{type(exc).__name__}: {exc}'[:500])
    if getattr(a, 'dump_top', 0):
        try:
            res['top_designs'] = zs_cli.dump_top(objective, a.dump_top, out, a.topology_seed)
        except Exception as exc:
            res['top_designs'] = dict(error=f'{type(exc).__name__}: {exc}'[:500])
    res['finished_utc'] = now()
    with open(out / 'result.json', 'x') as fh:
        json.dump(res, fh)
    print(json.dumps({k: res.get(k) for k in ('status', 'best', 'start_best', 'eval_count', 'evaluations_total',
                                              'wall_seconds', 'devices', 'evals_per_second', 's2ftx', 'self_check')}))
    if error is not None:
        raise error


if __name__ == '__main__':
    main()
