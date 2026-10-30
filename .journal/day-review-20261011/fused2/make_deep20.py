"""Build data/deep20.json: our 20 deepest designs (10 R4 fast-core bests, best stored design per R3 topology) as
library-style entries {topology, topology_seed, kv, loss, source} for DM2/TS1 (Oct 30). CPU, no evaluation."""
import json
from pathlib import Path

import s2ft_base as B
from dfbench.problems import UIFOProblem

rows = []
for c in range(1, 11):
    p = f'data/r4-dff-20261029/r4fr3dff-c{c}/result.json'
    d = json.loads(Path(p).read_text())
    rows.append((int(d['topology_seed']), d['best_bounded'], float(d['best']), p))
best = {}
for r in map(json.loads, Path('data/designs_r3.jsonl').read_text().splitlines()):
    t = int(r['topology_seed'])
    if r.get('best_bounded') and (t not in best or r['best'] < best[t]['best']):
        best[t] = r
rows += [(t, r['best_bounded'], float(r['best']), r.get('src')) for t, r in best.items()]
entries = []
for t, x, loss, src in rows:
    p = UIFOProblem(size=3, topology_seed=t)
    keys = [B.pair_key(q) for q in p.optimization_pairs]
    entries.append(dict(topology=str(p.topology_string),
                        topology_seed=t, kv=dict(zip(keys, map(float, x))), loss=loss, source=src))
Path('data/deep20.json').write_text(json.dumps(dict(note=__doc__, entries=entries)))
print(len(entries), sorted(round(e['loss'], 3) for e in entries))
