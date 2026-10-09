"""Deep-endpoint library: our own retained four-hour endpoints as donor designs.

Each entry stores the topology string, the endpoint loss and {pair_key: bounded
value} keyed exactly like N366's canonical index (`repr(pair[0])|repr(pair[1])`),
so the submission can transplant it onto any topology by key. The submission skips
entries whose topology equals the target, which keeps Round 3 and fresh-panel
evaluation leak-free.

    PYTHONPATH=. .venv/bin/python -m lab.structgen.library --out <file.json> [--max-loss 0.25] [--per-topology 4]
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
from collections import defaultdict
from pathlib import Path


def pair_key(pair) -> str:
    return f"{repr(pair[0])}|{repr(pair[1])}"


def collect(pattern='run_data/**/result.json'):
    """Endpoint rows (loss, topology_seed, source, bounded vector) from retained results."""
    rows = []
    for f in glob.glob(pattern, recursive=True):
        try:
            r = json.loads(Path(f).read_text())
        except (OSError, ValueError):
            continue
        if not isinstance(r, dict) or r.get('best_feasible_loss') is None or not r.get('best_bounded'):
            continue
        if r.get('topology_seed') is None:
            continue
        rows.append((float(r['best_feasible_loss']), int(r['topology_seed']), f, r['best_bounded']))
    return sorted(rows, key=lambda row: (row[0], row[2]))


def select(rows, max_loss=0.25, per_topology=4, min_gap=0.01):
    """Best endpoints per topology below max_loss, skipping near-duplicate losses
    (seed repeats of a deterministic audition land on the same design)."""
    chosen = defaultdict(list)
    for loss, topo, src, x in rows:
        picked = chosen[topo]
        if loss > max_loss or len(picked) >= per_topology:
            continue
        if any(abs(loss - other[0]) < min_gap for other in picked):
            continue
        picked.append((loss, topo, src, x))
    return [row for topo in sorted(chosen) for row in chosen[topo]]


def build(rows):
    from dfbench.problems import UIFOProblem
    entries, problems = [], {}
    for loss, topo, src, x in rows:
        if topo not in problems:
            problems[topo] = UIFOProblem(size=3, topology_seed=topo)
        p = problems[topo]
        keys = [pair_key(pair) for pair in p.optimization_pairs]
        if len(keys) != len(x):
            raise ValueError(f'{src}: {len(x)} values for {len(keys)} parameters')
        entries.append(dict(topology=p.topology_string, topology_seed=topo, loss=round(loss, 6),
                            source=src, kv={k: float(v) for k, v in zip(keys, x)}))
    return entries


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--max-loss', type=float, default=0.25)
    parser.add_argument('--per-topology', type=int, default=4)
    parser.add_argument('--rotate-max-loss', type=float, default=None,
                        help='add C4 quarter turns of entries at or below this loss (lab.structgen.symmetry)')
    args = parser.parse_args()
    entries = build(select(collect(), args.max_loss, args.per_topology))
    if args.rotate_max_loss is not None:
        from functools import lru_cache
        from dfbench.problems import UIFOProblem
        from .symmetry import augment
        pairs = lru_cache(None)(lambda t: UIFOProblem(size=3, topology=t).optimization_pairs)
        entries = augment(entries, pairs, args.rotate_max_loss)
    text = json.dumps(dict(entries=entries), sort_keys=True, separators=(',', ':'))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text)
    print(len(entries), 'entries from', len({e['topology'] for e in entries}), 'topologies',
          'sha256', hashlib.sha256(text.encode()).hexdigest()[:16])


if __name__ == '__main__':
    main()
