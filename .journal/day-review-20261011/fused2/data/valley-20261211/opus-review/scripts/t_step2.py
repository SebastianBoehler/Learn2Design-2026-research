import sys; sys.path.insert(0,'/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026')
import numpy as np
from lab.valley.step import saddle_free_step, KAPPA
rng=np.random.default_rng(0)
def at(gq,d,mu):
    u=gq/(d+mu); return -u/(1+gq@u/KAPPA)
worst=0;cnt=0
for trial in range(2000):
    D=rng.integers(2,40)
    Q,_=np.linalg.qr(rng.normal(size=(D,D)))
    lam=rng.normal(size=D)*10.0**rng.uniform(-14,8,size=D)
    g=rng.normal(size=D)*10.0**rng.uniform(-3,3)
    d=np.maximum(np.abs(lam),1e-12); gq=Q.T@g
    Delta=np.linalg.norm(at(gq,d,0))*10.0**rng.uniform(-6,0.5)
    p,mu=saddle_free_step(Q,lam,g,Delta)
    if mu>0:
        cnt+=1
        assert np.linalg.norm(p)<=Delta
        r=np.linalg.norm(at(gq,d,mu*(1-1e-10)))
        worst=max(worst,(Delta-r)/Delta)
        assert np.allclose(p,Q@at(gq,d,mu),rtol=1e-12,atol=0)
print(cnt,'max slack at mu*(1-1e-10):',worst)
