"""Check A (Nov 26): do deep designs use fewer series arms than their topology allows? CPU only, offline.

Physics review: deep UIFO designs route one carrier through 2-3 long arms in series, joined at directional-beamsplitter
(dbs) cells, each near 3.5 MW; a third series arm was estimated to be worth about the gap to the Round 4 leaders.
PF1 showed that writing a random 2-3-leg chain into a resonant start adds nothing at 1500 steps. Untested: whether the
longest chain a topology admits limits depth. For every topology with stored designs this script
  (1) finds the longest series chain the topology admits (pf_sweep.chains generalised, cap --cap legs) and how many
      distinct chains reach it,
  (2) traces the carrier of each stored design (pf0_power_census tracer) and finds its longest realised hot chain:
      consecutive legs above 3 MW (and, separately, 1 MW) joined at distinct dbs cells, same rule as (1),
  (3) writes one JSON row per design; chainmax_readout.py relates loss to realised length and to the gap.
Leg, chain and hot-leg definitions are exactly PF0/PF1's (a leg is hot when both its end mirrors carry the power).

    python chainmax_census.py [--fast] [--shard i/n] > data/chainmax-20261126/census-i.jsonl
--fast keeps 4 designs per PF1/PZ1/KL1 arm instead of 16; --shard i/n keeps topologies with seed % n == i;
--finals-only skips the long-horizon designs (used for the second pass, census-f*.jsonl).
"""
import glob, json, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pf0_power_census import legs  # noqa: E402

D = 'data'
CAP = 8


def leg_graph(problem):
    """Legs present in the topology (both end mirrors exist) and the dbs cells."""
    comp = {k.split('.')[0] for k in problem._q_metadata[4]}
    table = [(a, b, tuple(ends)) for a, b, ends in legs() if a in comp and b in comp]
    dbs = {c for c, (k, _) in problem._centers.items() if k == 'directional_beamsplitter'}
    return table, dbs


def longest_chains(table, dbs, allowed=None, cap=CAP):
    """(max legs, number of distinct max chains, one example). Same growth rule as pf_sweep.chains: consecutive legs
    share a dbs cell, every junction cell used once, no leg reused; a chain and its reverse count once."""
    allowed = set(range(len(table))) if allowed is None else set(allowed)
    best = [0 if not allowed else 1, set(), None]

    def grow(seq, junctions):
        n = len(seq)
        if n >= 2:
            key = min((tuple(seq), tuple(junctions)), (tuple(seq[::-1]), tuple(junctions[::-1])))
            if n > best[0]:
                best[0], best[1], best[2] = n, {key}, key
            elif n == best[0]:
                best[1].add(key)
        if n == cap:
            return
        for c in set(table[seq[-1]][2]) & dbs - set(junctions):
            for k in allowed:
                if k not in seq and c in table[k][2]:
                    grow(seq + [k], junctions + [c])
    for i in allowed:
        grow([i], [])
    n_max = len(best[1]) if best[0] >= 2 else len(allowed)
    ex = None if best[2] is None else dict(legs=[f'{table[i][0]}|{table[i][1]}' for i in best[2][0]],
                                           junctions=list(best[2][1]))
    return best[0], n_max, ex


def tracer(problem, table):
    from differometor.simulate import simulate
    names = problem._q_metadata[4]
    comp = {}
    for k, v in names.items():
        comp.setdefault(k.split('.')[0], []).append(int(v))

    def leg_mw(x):
        q = simulate(**{**problem._q_arrays, 'optimized_parameters': np.asarray(x, float)})
        pw = np.abs(np.asarray(q[0]).reshape(-1)) ** 2 / 2.0
        mx = {k: float(pw[ix].max()) for k, ix in comp.items()}
        return np.array([min(mx[a], mx[b]) / 1e6 for a, b, _ in table])
    return leg_mw


def designs():
    """(topology_seed, source, horizon, label, loss, x) for every stored design with parameters."""
    if '--finals-only' in sys.argv:
        yield from finals()
        return
    for f in sorted(glob.glob(f'{D}/init1-20261030/raw/*/result.json')):
        d = json.load(open(f))
        if d.get('status') == 'success' and d.get('best_bounded'):
            yield d['topology_seed'], 'init1', '4h', os.path.basename(os.path.dirname(f)), d['best'], d['best_bounded']
    for f in sorted(glob.glob(f'{D}/h2h-20261105/raw/*/result.json')):
        d = json.load(open(f))
        if d.get('status') == 'success' and d.get('best_bounded'):
            yield d['topology_seed'], 'h2h', '4h', os.path.basename(os.path.dirname(f)), d['best'], d['best_bounded']
    for f in sorted(glob.glob(f'{D}/r4-dff-20261029/*/result.json')):
        d = json.load(open(f))
        yield d['topology_seed'], 'r4dff', '4h', os.path.basename(os.path.dirname(f)), d['best'], d['best_bounded']
    for i, line in enumerate(open(f'{D}/designs_r3.jsonl')):
        r = json.loads(line)
        if r.get('best_bounded'):
            yield r['topology_seed'], 'designs_r3', 'stored', f"{i}:{r.get('src')}", r['best'], r['best_bounded']
    yield from finals()


def finals():
    """Best designs per arm of the 1500-step PF1/PZ1/KL1 screens (best16 lists are sorted by merit)."""
    per_arm = 4 if '--fast' in sys.argv else 16
    for tag in ('pf1-20261102', 'pz1-20261104', 'kl1-20261105'):
        for f in sorted(glob.glob(f'{D}/{tag}/raw/*.json')):
            d = json.load(open(f))
            for arm, v in d['arms'].items():
                for j, (m, x) in enumerate(list(zip(v['best16_merit'], v['best16_x']))[:per_arm]):
                    yield (d['topology_seed'], tag.split('-')[0], '1500', f"{d.get('target', os.path.basename(f))}"
                           f":{arm}:{j}", m, x)


def main():
    from dfbench.problems import UIFOProblem
    cache = {}
    shard = next((a.split('=')[1] if '=' in a else sys.argv[sys.argv.index(a) + 1] for a in sys.argv
                  if a.startswith('--shard')), '0/1')
    si, sn = map(int, shard.split('/'))
    for topo, src, hor, label, loss, x in designs():
        if int(topo) % sn != si:
            continue
        if topo not in cache:
            p = UIFOProblem(size=3, n_frequencies=50, topology_seed=int(topo))
            table, dbs = leg_graph(p)
            lmax, nmax, ex = longest_chains(table, dbs)
            cache[topo] = (p, table, dbs, tracer(p, table), len(x))
            print(json.dumps(dict(kind='topology', topology_seed=topo, topology=str(p.topology_string),
                                  n_legs=len(table), n_dbs=len(dbs), lmax=lmax, n_max_chains=nmax, example=ex,
                                  legs=[f'{a}|{b}' for a, b, _ in table], ends=[list(e) for *_, e in table],
                                  dbs=sorted(dbs), cells=sorted(p._centers))),
                  flush=True)
        p, table, dbs, tr, nx = cache[topo]
        if len(x) != nx:
            print(json.dumps(dict(kind='skip', topology_seed=topo, source=src, label=label, why='dim')), flush=True)
            continue
        mw = tr(x)
        row = dict(kind='design', topology_seed=topo, source=src, horizon=hor, label=label, loss=float(loss),
                   n3=int((mw > 3.0).sum()), n1=int((mw > 1.0).sum()), max_mw=round(float(mw.max()), 4),
                   leg_mw=[round(float(v), 4) for v in mw])
        for thr, tag in ((3.0, '3'), (1.0, '1')):
            hot = [i for i in range(len(table)) if mw[i] > thr]
            n, cnt, ex = longest_chains(table, dbs, hot) if hot else (0, 0, None)
            row[f'chain{tag}'], row[f'chain{tag}_legs'] = n, (ex or {}).get('legs')
        print(json.dumps(row), flush=True)


def _quiet():
    """UIFOProblem prints its seed on stdout; keep stdout pure JSON lines."""
    import builtins
    raw = builtins.print
    builtins.print = lambda *a, **k: raw(*a, **k) if a and str(a[0]).startswith('{') else raw(*a, file=sys.stderr)


if __name__ == '__main__':
    _quiet()
    main()
