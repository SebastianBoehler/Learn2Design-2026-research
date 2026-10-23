"""Z2 power homotopy (Oct 23; research only): two fused_runner phases in one job, one result.json.

Phase 1 (budget f*B): no-donor S2fTX (empty library) at --power-margin K (default 4), dumping its best
  --top distinct feasible designs (top_designs.json; feasible at K x the limits, so infeasible at the
  official limits by construction).
Phase 2 (the rest): S2fTX at the official limits with those designs as a self-generated library
  (--library self_library.json --allow-own-topology; without the flag the own-orbit exclusion would drop
  every entry). C4 rotations are not added: a rotation maps a design onto a different topology string.
Budget: phase-2 budget = B - f*B - (phase-1 wall - phase-1 budget), so the second process start + compile
  is paid out of B and the job's wall clock stays ~ one normal run (one start-up overhead + B).
result.json: phase 2's result.json (fused_runner schema; best = best official-limit feasible loss), with
  task/budget/optimizer of the whole job, curve times shifted onto the job's budget axis
  (t + B - budget2; raw phase-2 times in curve_phase2), eval counts summed over both phases, and
  a `homotopy` block (fractions, budgets, walls, overheads, phase-1 best at K, library sha).

    python homotopy_runner.py --topology-seed S --optimizer-seed O --budget 7200 --out runs/zs-Z2-S \
        [--fraction 0.3] [--margin 4] [--top 32] -- --k-steps 32 --commit-rows 4 --eval-equivalent
"""
from __future__ import annotations

import argparse, datetime as dt, hashlib, json, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EMPTY = HERE / 'assets' / 'lib-empty.json'
MIN_PHASE2 = 60.0  # seconds; below this phase 2 is not started


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def phase2_budget(total: float, wall1: float, budget1: float) -> float:
    return total - budget1 - max(wall1 - budget1, 0.0)


def build_self_library(top: dict, prior: float = 0.2) -> dict:
    """top_designs.json -> library JSON (s2ft_base.load_library format), same topology for every entry."""
    entries = []
    for i, d in enumerate(top['designs']):
        if len(d['x']) != len(top['keys']):
            raise ValueError(f'design {i}: {len(d["x"])} values for {len(top["keys"])} keys')
        entries.append(dict(topology=top['topology'], topology_seed=top['topology_seed'], loss=round(float(d['loss']), 6),
                            lock_prior=prior, source=f'homotopy-phase1#{i}', kv=dict(zip(top['keys'], map(float, d['x'])))))
    return dict(entries=entries)


def merge_results(r1: dict, r2: dict, meta: dict, task: str, total: float) -> dict:
    res = dict(r2)
    shift = total - float(r2['budget'])
    res.update(task=task, budget=total, optimizer='s2ftx-homotopy', curve_phase2=r2.get('curve', []),
               curve=[[t + shift, b] for t, b in r2.get('curve', [])])
    for k in ('eval_count', 'evaluations_total', 'log_call_count'):
        if k in r1 or k in r2:
            res[k] = int(r1.get(k, 0)) + int(r2.get(k, 0))
    res['phase_eval_counts'] = [r1.get('eval_count'), r2.get('eval_count')]
    res['homotopy'] = meta
    return res


def run_phase(cmd, log):
    t = time.monotonic()
    with open(log, 'w') as fh:
        rc = subprocess.call(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=HERE)
    return rc, time.monotonic() - t


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--topology-seed', type=int, required=True); ap.add_argument('--optimizer-seed', type=int, required=True)
    ap.add_argument('--budget', type=float, required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--fraction', type=float, default=0.3); ap.add_argument('--margin', type=float, default=4.0)
    ap.add_argument('--top', type=int, default=32)
    ap.add_argument('rest', nargs=argparse.REMAINDER, help='after --: extra fused_runner flags for both phases')
    a = ap.parse_args(argv)
    extra = [x for x in a.rest if x != '--']
    out = Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    if (out / 'result.json').exists():
        sys.exit('result.json exists; refusing to overwrite')
    t_job, py, runner = time.monotonic(), sys.executable, str(HERE / 'fused_runner.py')
    common = ['--topology-seed', str(a.topology_seed), '--budget']
    b1 = a.fraction * a.budget
    meta = dict(fraction=a.fraction, margin=a.margin, top=a.top, budget_total=a.budget, budget1=b1, extra=extra,
                start_utc=now(), optimizer_seeds=[a.optimizer_seed, a.optimizer_seed + 1])
    cmd1 = [py, runner, *common, str(b1), '--optimizer-seed', str(a.optimizer_seed), '--out', str(out / 'phase1'),
            '--library', str(EMPTY), '--power-margin', str(a.margin), '--dump-top', str(a.top), *extra]
    rc1, wall1 = run_phase(cmd1, out / 'phase1.log')
    meta.update(rc1=rc1, wall1=wall1, overhead1=wall1 - b1)
    r1 = json.loads((out / 'phase1' / 'result.json').read_text()) if (out / 'phase1' / 'result.json').exists() else {}
    meta['phase1_best_at_margin'] = r1.get('best')
    lib_path = out / 'self_library.json'
    top_file = out / 'phase1' / 'top_designs.json'
    lib = build_self_library(json.loads(top_file.read_text())) if top_file.exists() else dict(entries=[])
    lib_text = json.dumps(lib, sort_keys=True, separators=(',', ':'))
    lib_path.write_text(lib_text)
    meta['library'] = dict(path=str(lib_path), entries=len(lib['entries']),
                           sha256=hashlib.sha256(lib_text.encode()).hexdigest())
    b2 = phase2_budget(a.budget, wall1, b1)
    meta['budget2'] = b2
    if b2 < MIN_PHASE2:
        res = dict(r1, task=out.name, budget=a.budget, optimizer='s2ftx-homotopy', status='failed', best=None,
                   error=f'phase-2 budget {b2:.0f}s < {MIN_PHASE2:.0f}s', homotopy=meta)
    else:
        cmd2 = [py, runner, *common, str(b2), '--optimizer-seed', str(a.optimizer_seed + 1), '--out',
                str(out / 'phase2'), '--library', str(lib_path), '--allow-own-topology', *extra]
        rc2, wall2 = run_phase(cmd2, out / 'phase2.log')
        meta.update(rc2=rc2, wall2=wall2, overhead2=wall2 - b2)
        p2 = out / 'phase2' / 'result.json'
        if p2.exists():
            res = merge_results(r1, json.loads(p2.read_text()), meta, out.name, a.budget)
        else:
            res = dict(task=out.name, budget=a.budget, optimizer='s2ftx-homotopy', status='failed', best=None,
                       error=f'phase 2 wrote no result.json (rc {rc2})', homotopy=meta)
    meta['wall_total'] = time.monotonic() - t_job
    res['job_wall_seconds'] = meta['wall_total']
    res['finished_utc'] = now()
    with open(out / 'result.json', 'x') as fh:
        json.dump(res, fh)
    print(json.dumps({k: res.get(k) for k in ('status', 'best', 'job_wall_seconds')} | dict(
        homotopy={k: meta.get(k) for k in ('wall1', 'overhead1', 'budget2', 'wall2', 'overhead2', 'phase1_best_at_margin')})))
    return 0 if res.get('status') == 'success' else 1


if __name__ == '__main__':
    sys.exit(main())
