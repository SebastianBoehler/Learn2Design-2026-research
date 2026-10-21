"""Cluster task runner for the GraviTune optimizer baseline (gt_opt.py) on the differometor-fast core.

Same CLI and result.json schema as fused_runner.py (task, topology_seed, optimizer_seed, best, curve,
phase_log, eval_count, evaluations_total, evals_per_second, status, best_bounded, core, ...), so results pair
with S2fTX runs by (topology, seed, budget, band). The Objective is
differometor_fast.make_fast_objective(..., jit_vmaps=True); the algorithm is GraviTune's (gt_opt.BASELINE;
docs/research/2026-10-21-gravitune-optimizer-baseline.md). Extra fields: optimizer='gravitune_adam',
gravitune_config, gravitune_runs (one row per restart) and gravitune (counters).

    PYTHONPATH=<differometor-fast>/src:<fused2> python gt_runner.py --topology-seed S --optimizer-seed O \
        --budget SECONDS --out DIR [--band supernova] [--topology CDAGBFAHB-LSHSSLSSSLLS]
        [--set optimizer_algorithm=na_adam --set noise_std_start=0.64 ...] [--pool-chunk 8]
"""
import argparse, datetime as dt, hashlib, json, os, socket, sys, time
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SOURCES = ('gt_opt.py', 'gt_runner.py')


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def sha_files(paths):
    h = hashlib.sha256()
    for p in paths:
        h.update(p.encode()); h.update((Path(HERE) / p).read_bytes())
    return h.hexdigest()


def parse_set(items):
    """--set key=value overrides of gt_opt.BASELINE (value parsed as JSON, else kept as a string)."""
    out = {}
    for it in items or []:
        k, _, v = it.partition('=')
        try:
            out[k] = json.loads(v)
        except json.JSONDecodeError:
            out[k] = v
    return out


def best_curve(objective):
    """(best feasible loss, [[t, best]], raw params of the best row) over the logged histories."""
    import numpy as np
    t = np.asarray(objective.time_steps, float)
    L, F, P = objective.loss_history, objective.is_feasible_history, objective.params_history
    best, curve, best_raw = np.inf, [], None
    for i in range(min(len(t), len(L))):
        l = np.atleast_1d(np.asarray(L[i], float))
        f = np.atleast_1d(np.asarray(F[i], bool)) if F[i] is not None else None
        if f is None or len(f) != len(l):
            continue
        ok = f & np.isfinite(l)
        if ok.any():
            k = int(np.argmin(np.where(ok, l, np.inf)))
            if l[k] < best:
                best = float(l[k]); curve.append([float(t[i]), best])
                p = np.asarray(P[i], float); best_raw = p[k] if p.ndim == 2 else p
    return best, curve, best_raw


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--topology-seed', type=int, required=True); ap.add_argument('--optimizer-seed', type=int, required=True)
    ap.add_argument('--budget', type=float, required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--fast', action='store_true', help='accepted for CLI parity; the core is always differometor-fast')
    ap.add_argument('--kind', default='root', choices=['root', 'dense', 'auto'])
    ap.add_argument('--engine', default='v1')
    ap.add_argument('--carrier-refine', type=int, default=3); ap.add_argument('--core-refine', type=int, default=2)
    ap.add_argument('--max-evals', type=int, default=None)
    ap.add_argument('--match-evals', default=None, help='result.json whose evaluations_total becomes --max-evals')
    ap.add_argument('--band', default=None, help='GraviTune band objective (differometor-fast >= 6025ae7)')
    ap.add_argument('--topology', default=None,
                    help='GraviTune topology string instead of the seed (reproduction checks; seed is then recorded only)')
    ap.add_argument('--set', action='append', default=[], metavar='KEY=VALUE', help='override a gt_opt.BASELINE key')
    ap.add_argument('--pool-chunk', type=int, default=8, help='initial-guess pool batch (speed only)')
    a = ap.parse_args(argv)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if (out / 'result.json').exists():
        sys.exit('result.json exists; refusing to overwrite')
    if a.match_evals:
        m = json.load(open(a.match_evals)); a.max_evals = int(m.get('evaluations_total', m['eval_count']))
    import jax
    import differometor_fast as dff
    from gt_opt import GraviTuneAdam
    algorithm = GraviTuneAdam(pool_chunk=a.pool_chunk, **parse_set(a.set))
    res = dict(schema='learn2design.ferranti-result.v1', task=out.name, topology_seed=a.topology_seed,
               optimizer_seed=a.optimizer_seed, budget=a.budget, max_evals=a.max_evals, host=socket.gethostname(),
               job_id=os.environ.get('SLURM_JOB_ID'), cluster=os.environ.get('SLURM_CLUSTER_NAME'),
               optimizer='gravitune_adam', gravitune_config=algorithm.cfg, pool_chunk=a.pool_chunk, band=a.band,
               topology=a.topology, package_sha256=sha_files(SOURCES), worker_start_utc=now(),
               devices=[str(d) for d in jax.devices()])
    res['objective_construct_start_utc'] = now()
    objective = dff.make_fast_objective(
        None if a.topology else a.topology_seed, kind=a.kind, carrier_refine=a.carrier_refine,
        core_refine=a.core_refine, engine=a.engine, jit_vmaps=True, **({'band': a.band} if a.band else {}),
        **({'problem_kwargs': {'topology': a.topology}} if a.topology else {}),
        max_time=a.budget, max_evals=a.max_evals, verbose=0, save_batched_params_history=True,
        save=['is_feasible', 'batched_loss', 'batched_is_feasible'])
    problem = objective._problem
    res['core'] = dict(fast=True, kind=a.kind, engine=a.engine, differometor_fast_version=dff.__version__,
                       differometor_fast_path=os.path.dirname(dff.__file__), jit_vmaps=True,
                       topology_string=str(objective.problem_spec['params'].get('topology')),
                       fast_info={k: str(v) for k, v in getattr(problem, '_fast_info', {}).items()})
    t0 = time.monotonic(); error = None
    try:
        algorithm.optimize(objective, random_seed=a.optimizer_seed)
    except BaseException as exc:
        error = exc
    finish(res, objective, algorithm, error, t0, out)


def finish(res, objective, algorithm, error, t0, out):
    import numpy as np
    res.update(wall_seconds=time.monotonic() - t0, objective_seconds_at_return=float(objective.time_elapsed),
               eval_count=int(objective.eval_count), log_call_count=int(objective.log_call_count),
               phase_log=list(algorithm.phase_log), status='success' if error is None else 'failed',
               gravitune=dict(algorithm.stats), gravitune_runs=list(algorithm.runs))
    res['evaluations_total'] = res['eval_count']
    res['evals_per_second'] = res['evaluations_total'] / max(res['objective_seconds_at_return'], 1e-9)
    best, curve, best_raw = best_curve(objective)
    res['best'] = None if not np.isfinite(best) else best
    res['curve'] = curve
    if best_raw is not None:
        import jax.numpy as jnp
        res['best_bounded'] = np.asarray(objective._map_unbounded_to_bounded(jnp.asarray(best_raw))).tolist()
    if error is not None:
        res['error'] = f'{type(error).__name__}: {error}'
    elif not curve:
        res.update(status='failed', error='no finite feasible evaluation')
    res['finished_utc'] = now()
    with open(out / 'result.json', 'x') as fh:
        json.dump(res, fh, default=float)
    print(json.dumps({k: res.get(k) for k in ('status', 'best', 'eval_count', 'wall_seconds', 'devices',
                                              'evals_per_second', 'gravitune')}))
    if error is not None:
        raise error


if __name__ == '__main__':
    main()
