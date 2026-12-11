import sys; sys.path.insert(0,'/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026')
import numpy as np, jax
jax.config.update("jax_enable_x64", True)
from lab.valley.evaluator import make_objective, Evaluator
from lab.valley.starts import make_starts, FUSED
obj,_=make_objective(98591154,'reference')
pairs=obj.optimization_pairs; b=np.asarray(obj.bounds)
starts,lin,_=make_starts(FUSED/'data/assets/lib-v6.json',obj._problem.topology_string,pairs,b,48)
ev=Evaluator(obj,np.sqrt(2)); ch=ev.chart
y=ch.inverse(starts[:4])
i,j,_=ch.optics
nu=np.hypot(y[:,i],y[:,j]); print('small nu values',np.sort(nu[0])[:14])
print('R at those',np.sort(starts[0][i])[:14])
obj.start_logging()
bt=ev.evaluate(y)
L,G,A=obj.vmap_value_and_grad_aux(starts[:4])
print('loss chart roundtrip vs direct',bt.losses,np.asarray(L))
g=bt.gradients[0]; small=i[nu[0]<1e-4]
print('|g| in small-nu a,b coords',np.abs(g[small]).max(), np.abs(g[j[nu[0]<1e-4]]).max(),'overall median |g|',np.median(np.abs(g)))
