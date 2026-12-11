import sys,json; sys.path.insert(0,'/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026')
from lab.valley.starts import load_pool, placements, FUSED
from dfbench.problems import UIFOProblem
pool,_=load_pool(FUSED/'data/assets/lib-v6.json',48)
orb={min(r[0] for r in placements(e['topology'])):e for e in pool}
lib=json.load(open(FUSED/'data/assets/lib-v6.json'))['entries']
liborb={min(r[0] for r in placements(e['topology'])) for e in lib}
cases=json.load(open(FUSED/'data/hx4-20261128/dev-cases.json'))['cases']
st1=[json.loads(l) for l in open(FUSED/'data/st1-20261128/starts.jsonl')]
for c in cases+[dict(case=r['case'],topology_seed=r['topology_seed']) for r in st1]:
    T=UIFOProblem(size=3,topology_seed=c['topology_seed']).topology_string
    o=min(r[0] for r in placements(T))
    print(c['case'],T,'in pool' if o in orb else '-', 'in lib' if o in liborb else '-')
print('pool loss range',pool[0]['loss'],pool[-1]['loss'])
