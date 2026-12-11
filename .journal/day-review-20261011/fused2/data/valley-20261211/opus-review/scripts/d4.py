import sys, json, gc; sys.path.insert(0,'/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026')
import numpy as np, jax
jax.config.update("jax_enable_x64", True)
from dfbench import Objective
from dfbench.problems import UIFOProblem
from lab.valley.starts import placements, transfer, FUSED, load_pool
pool,_=load_pool(FUSED/'data/assets/lib-v6.json',48)
out=[]
for entry in [pool[0], pool[7]]:
    T=entry['topology']
    for placed,mir,turns in placements(T):
        obj=Objective(UIFOProblem(size=3, topology=placed), verbose=0); obj.set_space_mode(unbounded=False)
        x=transfer(entry['kv'],obj.optimization_pairs,np.asarray(obj.bounds),mir,turns)
        obj.start_logging(); loss=float(obj.vmap_value_and_grad_aux(x[None])[0][0])
        row=dict(donor=T,placed=placed,mirror=mir,turns=turns,library_loss=entry['loss'],loss=loss)
        print(json.dumps(row),flush=True); out.append(row)
        del obj; jax.clear_caches(); gc.collect()
json.dump(out,open(sys.argv[1],'w'),indent=1)
