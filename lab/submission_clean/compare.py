"""Seed-matched comparison of package arms against the exact-449 control (`clean`).

Reads `result.json` files written by lab.submission_clean.arm (retired Round 3 cases
and prospective topologies), pairs every arm with the control on the same topology
and optimizer seed, averages pairs within a topology, then weights topologies
equally. Round 3 cases and fresh (prospective) topologies are reported separately,
with leave-one-topology-out ranges.

    .venv/bin/python -m lab.submission_clean.compare run_data/policies-20261007/raw [--sync ROOT ...]
"""
from __future__ import annotations

import argparse
import json
import subprocess
from collections import defaultdict
from pathlib import Path

import numpy as np

REMOTE = '/mnt/lustre/work/gehler/gfh527/learn2design'


def load(raw: Path):
    rows = defaultdict(dict)  # (topology key, seed key) -> {variant: loss}
    for f in raw.glob('*/tasks/*/result.json'):
        r = json.loads(f.read_text())
        if 'variant' not in r or r.get('best_feasible_loss') is None:
            continue
        if r.get('case'):
            key = (f"R3c{r['case']}", r.get('seed_offset', 0))
        else:
            key = (f"T{r['topology_seed']}", r['optimizer_seed'])
        rows[key][r['variant']] = float(r['best_feasible_loss'])
    return rows


def summarize(rows, control='clean'):
    out = {}
    for group in ('R3', 'fresh'):
        per = defaultdict(lambda: defaultdict(list))
        for (topo, _), row in rows.items():
            if (topo.startswith('R3')) != (group == 'R3') or control not in row:
                continue
            for arm, loss in row.items():
                if arm != control:
                    per[arm][topo].append(loss - row[control])
        for arm, topos in per.items():
            means = np.array([np.mean(v) for v in topos.values()])
            loo = [(means.sum() - x) / (len(means) - 1) for x in means] if len(means) > 1 else []
            out[(arm, group)] = dict(mean=float(means.mean()), topologies=len(means),
                                     pairs=sum(len(v) for v in topos.values()),
                                     better=int((means < 0).sum()),
                                     loo=(float(min(loo)), float(max(loo))) if loo else None,
                                     per_topology={t: float(np.mean(v)) for t, v in sorted(topos.items())})
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('raw', type=Path, help='directory holding <root>/tasks/*/result.json')
    parser.add_argument('--sync', nargs='*', default=[], help='remote root names to rsync first')
    parser.add_argument('--table', action='store_true', help='print every paired row')
    args = parser.parse_args()
    for root in args.sync:
        dest = args.raw / root / 'tasks'
        dest.mkdir(parents=True, exist_ok=True)
        subprocess.run(['rsync', '-a', f'mlcloud-galvani:{REMOTE}/{root}/tasks/', f'{dest}/'], check=False)
    rows = load(args.raw)
    if args.table:
        for key in sorted(rows, key=str):
            row = rows[key]
            c = row.get('clean')
            print(f'{key}: ' + '  '.join(f'{v} {x:.3f}' + (f'({x - c:+.3f})' if c is not None and v != 'clean' else '')
                                          for v, x in sorted(row.items())))
    for (arm, group), s in sorted(summarize(rows).items()):
        loo = f"LOO {s['loo'][0]:+.3f}..{s['loo'][1]:+.3f}" if s['loo'] else ''
        print(f"{arm:6s} {group:5s} mean {s['mean']:+.4f} over {s['topologies']} topologies "
              f"({s['pairs']} pairs), better on {s['better']} {loo}")


if __name__ == '__main__':
    main()
