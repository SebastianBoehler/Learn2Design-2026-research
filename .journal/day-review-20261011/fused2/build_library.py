"""Donor library v(k+1) = base library + deep designs from fast runs, with exact C4 rotations.

Research tool for the donor-factory loop (Oct 18, post-competition). Inputs are JSONL rows or
result.json files with {topology_seed, best, best_bounded} (best_bounded in that problem's
optimization_pairs order). Per topology it keeps the best --per-topology designs at or below
--max-loss whose losses differ by >= --min-gap, adds their three quarter turns (symmetry.py, a copy
of lab/structgen/symmetry.py) and appends them to the base entries with lock_prior --prior (default 0.1986 = the base prior of 527/800 v1 entries, i.e. no lock evidence).
Entries are keyed like the S2fT library, so S2fTX's own-orbit exclusion keeps runs leak-free.

    python build_library.py --base assets/endpoint_library.json --designs a.jsonl 'runs/fac-*/result.json' \
        --out lib-v2n.json [--prior 0.1986] [--per-topology 4] [--max-loss 0.0] [--exclude-seeds 1,2]
"""
import argparse, glob, hashlib, json
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from symmetry import augment


def pair_key(pair) -> str:
    return f"{repr(pair[0])}|{repr(pair[1])}"


def read_rows(patterns):
    rows = []
    for pat in patterns:
        for f in sorted(glob.glob(pat)):
            text = Path(f).read_text()
            items = [json.loads(l) for l in text.splitlines() if l.strip()] if f.endswith('.jsonl') else [json.loads(text)]
            for r in items:
                if r.get('best') is None or not r.get('best_bounded') or r.get('topology_seed') is None:
                    continue
                if r.get('status', 'success') != 'success':
                    continue
                rows.append((float(r['best']), int(r['topology_seed']), f, r['best_bounded']))
    return sorted(rows, key=lambda r: (r[0], r[2]))


def select(rows, max_loss, per_topology, min_gap, exclude):
    chosen = defaultdict(list)
    for loss, topo, src, x in rows:
        picked = chosen[topo]
        if topo in exclude or loss > max_loss or len(picked) >= per_topology:
            continue
        if any(abs(loss - o[0]) < min_gap for o in picked):
            continue
        picked.append((loss, topo, src, x))
    return [r for t in sorted(chosen) for r in chosen[t]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', required=True); ap.add_argument('--designs', nargs='+', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--prior', type=float, default=0.1986)
    ap.add_argument('--per-topology', type=int, default=4); ap.add_argument('--min-gap', type=float, default=0.01)
    ap.add_argument('--max-loss', type=float, default=0.0); ap.add_argument('--exclude-seeds', default='')
    a = ap.parse_args()
    from dfbench.problems import UIFOProblem
    exclude = {int(s) for s in a.exclude_seeds.split(',') if s}
    base = json.loads(Path(a.base).read_text())['entries']
    new, problems = [], {}
    for loss, topo, src, x in select(read_rows(a.designs), a.max_loss, a.per_topology, a.min_gap, exclude):
        p = problems.setdefault(topo, UIFOProblem(size=3, topology_seed=topo))
        keys = [pair_key(q) for q in p.optimization_pairs]
        if len(keys) != len(x):
            raise ValueError(f'{src}: {len(x)} values for {len(keys)} parameters')
        new.append(dict(topology=p.topology_string, topology_seed=topo, loss=round(loss, 6), source=src,
                        lock_prior=a.prior, kv={k: float(v) for k, v in zip(keys, x)}))
    pairs = lru_cache(None)(lambda t: UIFOProblem(size=3, topology=t).optimization_pairs)
    new = augment(new, pairs, a.max_loss)
    text = json.dumps(dict(entries=base + new), sort_keys=True, separators=(',', ':'))
    Path(a.out).write_text(text)
    print(json.dumps(dict(out=a.out, base=len(base), added=len(new), added_topologies=len({e['topology_seed'] for e in new}),
                          added_best=min((e['loss'] for e in new), default=None),
                          sha256=hashlib.sha256(text.encode()).hexdigest()[:16])))


if __name__ == '__main__':
    main()
