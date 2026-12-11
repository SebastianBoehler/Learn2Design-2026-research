import sys; sys.path.insert(0,'/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026')
import numpy as np
from fractions import Fraction as F
from lab.valley.secular import rank_one_eigh
# exact check of soft eigenvalues via secular function sign changes in rational arithmetic
def secular(lam,z,sigma,x):
    return 1+sigma*sum(zi*zi/(li-x) for li,zi in zip(lam,z))
rng=np.random.default_rng(3)
worst=0
for t in range(200):
    n=6
    lam=np.sort(np.concatenate([10.0**rng.uniform(-6,-2,3), 10.0**rng.uniform(12,16,3)]))
    z=np.concatenate([rng.normal(size=3)*1e-4, rng.normal(size=3)])
    sigma=10.0**rng.uniform(0,6)
    vals,W=rank_one_eigh(lam,z,sigma)
    dense=np.linalg.eigvalsh(np.diag(lam)+sigma*np.outer(z,z))
    L=[F(x) for x in lam]; Z=[F(x) for x in z]; S=F(sigma)
    for v in vals[:3]:
        # check sign change of secular fn within relative 1e-10 around v
        a,b=F(v)*(1-F(1,10**10)),F(v)*(1+F(1,10**10))
        fa,fb=secular(L,Z,S,a),secular(L,Z,S,b)
        ok=(fa*fb<=0)
        if not ok: worst+=1
    if t<3: print('soft secular',vals[:3],'dense eigh',dense[:3])
print('soft eigenvalues not within 1e-10 relative:',worst,'of',600)
