"""Cluster task runner for Polish (warm-start refinement of known designs) on the differometor-fast core.

Same result.json schema as fused_runner.py (stats under 's2ftx', optimizer='polish') plus
start_best (best fresh feasible loss of the logged starts) and polish (config, input identity,
start merits). Designs: JSONL rows with topology_seed, best, best_bounded (optimization_pairs order);
rows of other topologies or without best_bounded are ignored.

    PYTHONPATH=<differometor-fast>/src:<fused2> python polish_runner.py --topology-seed S \
        --designs designs.jsonl --budget SECONDS --out DIR [--chart] [--lr-start 0.02 --lr-end 0.0005]
"""
import argparse, hashlib, json, os, socket, sys, time
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fused_runner import finish, microbench, now, sha_files  # noqa: E402

SOURCES = ('polish.py', 'fused_kernel.py', 'chart.py', 's2ft_base.py')


def load_designs(path, topology_seed):
    rows = []
    for line in Path(path).read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            if int(r.get('topology_seed', -1)) == int(topology_seed) and r.get('best_bounded') is not None:
                rows.append(r)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topology-seed', type=int, required=True); ap.add_argument('--designs', required=True)
    ap.add_argument('--budget', type=float, required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--optimizer-seed', type=int, default=0)
    ap.add_argument('--kind', default='root', choices=['root', 'dense', 'auto'])
    ap.add_argument('--band', default=None, help='GraviTune band objective (differometor-fast >= 6025ae7); default broadband')
    ap.add_argument('--engine', default='v1'); ap.add_argument('--carrier-refine', type=int, default=3)
    ap.add_argument('--core-refine', type=int, default=2); ap.add_argument('--eval-equivalent', action='store_true')
    ap.add_argument('--max-evals', type=int, default=None, help='counts logged + fused evaluations')
    ap.add_argument('--self-check', type=int, default=0)
    ap.add_argument('--max-starts', type=int, default=8); ap.add_argument('--k-steps', type=int, default=32)
    ap.add_argument('--lr-start', type=float, default=0.02); ap.add_argument('--lr-end', type=float, default=0.0005)
    ap.add_argument('--lr-shape', default='geom', choices=['geom', 'linear'])
    ap.add_argument('--chart', action='store_true'); ap.add_argument('--children', type=int, default=4)
    ap.add_argument('--chart-index', default='mirrors', choices=['mirrors', 's2ftc'])
    ap.add_argument('--child-steps', type=int, default=256)
    ap.add_argument('--child-kinds', default='noise,reopen,clone')
    ap.add_argument('--noise', type=float, default=0.05); ap.add_argument('--reopen', type=float, default=3.0)
    ap.add_argument('--child-lr-mult', type=float, default=1.0)
    ap.add_argument('--clone-lr-end', type=float, default=None, help='default lr_end / 10')
    ap.add_argument('--adopt-margin', type=float, default=0.0)
    ap.add_argument('--min-u', type=float, default=0.05)
    a = ap.parse_args()
    if not 1 <= a.max_starts <= 8:
        sys.exit('--max-starts must be in 1..8')
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if (out / 'result.json').exists():
        sys.exit('result.json exists; refusing to overwrite')
    designs = load_designs(a.designs, a.topology_seed)
    if not designs:
        sys.exit(f'no designs for topology {a.topology_seed} in {a.designs}')
    designs.sort(key=lambda r: float('inf') if r.get('best') is None else float(r['best']))
    cfg = {k: getattr(a, k) for k in ('max_starts', 'k_steps', 'lr_start', 'lr_end', 'lr_shape', 'chart', 'chart_index', 'children',
                                      'child_steps', 'child_kinds', 'noise', 'reopen', 'child_lr_mult',
                                      'clone_lr_end', 'adopt_margin', 'min_u')}
    res = dict(schema='learn2design.ferranti-result.v1', task=out.name, topology_seed=a.topology_seed,
               optimizer_seed=a.optimizer_seed, budget=a.budget, max_evals=a.max_evals, host=socket.gethostname(),
               job_id=os.environ.get('SLURM_JOB_ID'), cluster=os.environ.get('SLURM_CLUSTER_NAME'),
               optimizer='polish', k_steps=a.k_steps, chart=a.chart, band=a.band, package_sha256=sha_files(SOURCES),
               polish=dict(config=cfg, designs_path=os.path.abspath(a.designs),
                           designs_sha256=hashlib.sha256(Path(a.designs).read_bytes()).hexdigest(),
                           n_designs=len(designs), input_best=[r.get('best') for r in designs[:16]]),
               worker_start_utc=now())
    import jax
    import differometor_fast as dff
    from polish import Polish
    res['devices'] = [str(d) for d in jax.devices()]
    algorithm = Polish([r['best_bounded'] for r in designs], k_steps=a.k_steps, max_starts=a.max_starts,
                       lr_start=a.lr_start, lr_end=a.lr_end, lr_shape=a.lr_shape, chart=a.chart, children=a.children,
                       child_steps=a.child_steps, child_kinds=tuple(a.child_kinds.split(',')), noise=a.noise,
                       reopen=a.reopen, child_lr_mult=a.child_lr_mult, clone_lr_end=a.clone_lr_end,
                       adopt_margin=a.adopt_margin, min_u=a.min_u, chart_index=a.chart_index)
    res['objective_construct_start_utc'] = now()
    objective = dff.make_fast_objective(
        a.topology_seed, kind=a.kind, carrier_refine=a.carrier_refine, core_refine=a.core_refine, engine=a.engine,
        jit_vmaps=True, max_time=a.budget, max_evals=a.max_evals, verbose=0, **({'band': a.band} if a.band else {}),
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
    res['start_best'] = algorithm.start_best
    res['polish'].update(algorithm.start_info)
    finish(res, objective, algorithm, error, t0, a, out)


if __name__ == '__main__':
    main()
