import json, sys, numpy as np
sys.path.insert(0, '.')
from dfbench.problems import UIFOProblem
from s2ft_base import rank_donors, own_orbit
L=[e for e in json.load(open('assets/endpoint_library.json'))['entries'] if e.get('rotation',0)==0]
r3=[tuple(map(int,l.split())) for l in open('../r3cases.txt')]
r3seeds={t for _,t,_ in r3}
orbits=set()
picked=[]
for c,t,o in r3:
    tgt=UIFOProblem(size=3, topology_seed=t).topology_string
    orb=own_orbit(tgt)
    cand=[e for e in L if e['topology'] not in orb and e['topology_seed'] not in r3seeds]
    order=rank_donors([e['topology'] for e in cand],[e['loss'] for e in cand],tgt)
    n=0
    for i in order:
        s=cand[i]['topology_seed']
        if s in picked: continue
        picked.append(s); n+=1
        if n==3: break
rng=np.random.default_rng(20261018)
known={e['topology_seed'] for e in L}|r3seeds
fresh=[]
while len(fresh)<48-len(picked):
    s=int(rng.integers(1,2**31-1))
    if s not in known and s not in fresh: fresh.append(s)
json.dump(dict(near=picked, fresh=fresh), open('../factory_topos.json','w'))
print(len(picked), len(fresh))
