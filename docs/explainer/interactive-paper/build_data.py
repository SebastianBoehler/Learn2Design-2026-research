"""Evidence data for the interactive paper: official Round 3 board, local curves, paired panels.

Reads only frozen exports (official Round 3 release and the October 13 evening overview
inputs) and writes evidence.json. Other participants are shown by rank only.

    .venv/bin/python docs/explainer/interactive-paper/build_data.py
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OFFICIAL = ROOT / 'run_data/official_round3/1dc4d6e7d0ff/round3'
OVERVIEW = ROOT / 'run_data/overview-20261013-evening'
OUT = Path(__file__).resolve().parent / 'evidence.json'
OURS = 's_boehler'
GRID = [1, 2, 3, 5, 7.5, 10, 15, 20, 30, 45, 60, 75, 90, 120, 150, 180, 210, 240]

sys.path.insert(0, str(OVERVIEW))
from data import at, rows  # noqa: E402  (frozen overview loader)


def table(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def topology_strings(seeds):
    from dfbench.problems import UIFOProblem
    return {s: UIFOProblem(size=3, n_frequencies=5, topology_seed=s).to_spec()['topology'] for s in seeds}


def official():
    board = table(OFFICIAL / 'leaderboard.csv')
    ours = next(r for r in board if r['participant_id'] == OURS)
    label = {r['participant_id']: f"Rank {r['rank']}" for r in board}
    label[OURS] = 'Us (N366)'
    keep = {r['participant_id'] for r in board if int(r['rank']) <= 3} | {OURS}
    checkpoints = defaultdict(dict)
    for r in table(OFFICIAL / 'checkpoint_summary.csv'):
        if r['participant_id'] in keep:
            checkpoints[label[r['participant_id']]][int(r['elapsed_minutes'])] = float(r['mean_best_feasible_loss'])
    runs = defaultdict(dict)
    for r in table(OFFICIAL / 'runs.csv'):
        if r['participant_id'] in keep:
            runs[label[r['participant_id']]][int(r['run_number'])] = float(r['score_loss'])
    per_run_checkpoints = defaultdict(lambda: defaultdict(dict))
    for r in table(OFFICIAL / 'checkpoints.csv'):
        if r['participant_id'] in keep and r['best_feasible_loss']:
            per_run_checkpoints[label[r['participant_id']]][int(r['run_number'])][int(r['elapsed_minutes'])] = \
                float(r['best_feasible_loss'])
    return dict(
        participants=len(board),
        board=[dict(rank=int(r['rank']), mean=float(r['mean_feasible_loss']),
                    ours=r['participant_id'] == OURS) for r in board],
        ours_rank=int(ours['rank']),
        checkpoints=checkpoints, runs=runs, run_checkpoints=per_run_checkpoints)


def local_cases(seeds):
    out = {}
    for arm in ['C-s12', 'C2-s12']:
        data = rows(arm)
        cases = {}
        for run, seed in seeds.items():
            curves = [[at(r, m * 60) for m in GRID] for k, r in data.items() if k[0] == seed]
            cases[run] = dict(curves=[[None if np.isnan(v) else round(v, 4) for v in c] for c in curves],
                              best=round(float(np.mean([c[-1] for c in curves])), 4))
        out[arm.split('-')[0]] = cases
    return out


def panels():
    comparisons = [
        ('L − C2', 'malL-p12', 'malC2-p12', 'Expanded endpoint library (203 → 335 designs)'),
        ('R − C2', 'malRp1', 'malC2p1', '300 s learning-rate ramp-in after admission'),
        ('H − C2', 'H-all', 'C2-s12', 'Step × 0.2 after the first lock'),
        ('J − C2', 'malJp1', 'malC2p1', 'Locked step capped at 0.035'),
        ('C2 − C', 'C2-s12', 'C-s12', 'Library 166 → 203 designs'),
    ]
    out = []
    for name, a, b, change in comparisons:
        ra, rb = rows(a), rows(b)
        keys = sorted(ra.keys() & rb.keys())
        by_topology = defaultdict(lambda: defaultdict(list))
        for key in keys:
            for m in GRID:
                by_topology[key[0]][m].append(at(ra[key], m * 60) - at(rb[key], m * 60))
        series = []
        for m in GRID:
            means = np.array([np.mean(v[m]) for v in by_topology.values()])
            se = means.std(ddof=1) / np.sqrt(len(means))
            series.append([m, round(float(means.mean()), 4), round(float(se), 4)])
        endpoint = [dict(topology=int(t), delta=round(float(np.mean(v[240])), 4), n=len(v[240]))
                    for t, v in by_topology.items()]
        out.append(dict(name=name, change=change, a=a, b=b, pairs=len(keys),
                        series=series, endpoint=sorted(endpoint, key=lambda e: e['delta'])))
    return out


def main():
    seeds = {int(r['run_number']): int(r['topology_seed']) for r in table(OFFICIAL / 'seeds.csv')}
    evidence = dict(
        grid=GRID, seeds=seeds, topologies=topology_strings(seeds.values()),
        official=official(), local=local_cases(seeds), panels=panels(),
        summary=json.loads((OVERVIEW / "summary.json").read_text()),
        cutoff='2026-10-13 22:18 Europe/Berlin')
    OUT.write_text(json.dumps(evidence, separators=(',', ':')))
    print(f'wrote {OUT} ({OUT.stat().st_size / 1e3:.0f} kB)')


if __name__ == '__main__':
    main()
