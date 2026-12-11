import sys; sys.path.insert(0,'/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026')
import numpy as np
from lab.valley.secular import rank_one_eigh
rng=np.random.default_rng(1)
eps=np.finfo(float).eps
def check(lam,z,sigma):
    vals,W=rank_one_eigh(lam,z,sigma)
    A=np.diag(lam)+sigma*np.outer(z,z)
    orth=np.abs(W.T@W-np.eye(len(lam))).max()
    # residual per eigenpair, relative to max(|lambda'|, local scale)
    R=A@W-W*vals
    scale=np.abs(lam).max()+abs(sigma)*z@z
    res=np.linalg.norm(R,axis=0).max()/scale
    ref=np.linalg.eigvalsh(A)
    ev=np.abs(np.sort(vals)-ref).max()/scale
    return orth,res,ev,np.all(np.diff(vals)>=0)
W=dict(orth=0,res=0,ev=0)
for t in range(3000):
    n=rng.integers(1,50)
    kind=t%4
    if kind==0: lam=np.sort(rng.normal(size=n))
    elif kind==1: lam=np.sort(rng.choice([-1,1],n)*10.0**rng.uniform(-12,16,n))
    elif kind==2: lam=np.sort(np.round(rng.normal(size=n),1))  # ties
    else: lam=np.sort(np.concatenate([np.full(n//2,1e-3),10.0**rng.uniform(-12,16,n-n//2)]))
    z=rng.normal(size=n)*10.0**rng.uniform(-8,8,n) if kind==1 else rng.normal(size=n)
    if rng.random()<.2: z[rng.random(n)<.3]=0
    sigma=rng.choice([-1,1])*10.0**rng.uniform(-10,10)
    o,r,e,s=check(lam,z,sigma)
    W['orth']=max(W['orth'],o);W['res']=max(W['res'],r);W['ev']=max(W['ev'],e)
    assert s
print(W)
