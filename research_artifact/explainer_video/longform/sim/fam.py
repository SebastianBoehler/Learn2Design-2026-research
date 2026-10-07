from common import *
import sys
print('pairs sample', PAIRS[:3], flush=True)
from collections import Counter; print(Counter(PROPS), flush=True)
out=open('fam.jsonl','a')
def rec(name,x):
    t=time.time(); r=ev(x); r['name']=name; r['t']=round(time.time()-t,1); print(r,flush=True); out.write(json.dumps(r)+'\n'); out.flush()
rec('base',X0)
for fam in sorted(set(PROPS)):
    m=np.array([q==fam for q in PROPS])
    x=X0.copy(); x[m]=x[m]*(1+1e-6); x=np.clip(x,LO,HI); rec(f'rel1e-6:{fam}',x)
t=time.time()
g=np.array(jax.jit(jax.grad(p.objective_function))(jnp.array(X0)))
print('grad time',time.time()-t,flush=True)
np.save('grad_c6.npy',g)
json.dump(dict(props=PROPS,lo=LO.tolist(),hi=HI.tolist(),x0=X0.tolist(),pairs=[str(q) for q in PAIRS]),open('meta_c6.json','w'))
