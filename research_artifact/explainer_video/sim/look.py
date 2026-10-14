import json, numpy as np
from dfbench.problems import UIFOProblem
R='/workspace/artifacts/r3diag-cache/'
L=lambda i: json.load(open(R+i+'.json'))
p=UIFOProblem(size=3, topology_seed=L('w5-c4-N')['topology_seed'])
B=np.array(p.bounds); lo,hi=B[0],B[1]
X={i:np.array(L(i)['best_bounded']) for i in ['w5-c4-N','w8-c4-N.s1','w4-c4-sqzloose','w1-c4-N']}
U={k:(v-lo)/(hi-lo) for k,v in X.items()}
ks=list(U)
for a in ks:
  print(a,[round(float(np.linalg.norm(U[a]-U[b])),3) for b in ks],[int((np.abs(U[a]-U[b])>1e-3).sum()) for b in ks])
print([L(i)['phase_log'][:2] for i in ks])
p6=UIFOProblem(size=3, topology_seed=196619468)
x6=np.array(L('w6-c5-N')['best_bounded']); B6=np.array(p6.bounds)
for i,pr in enumerate(p6.optimization_pairs):
  if 'tuning' in str(pr): print(i, pr, round(x6[i],6), 'refl', [ (str(q),round(x6[j],8)) for j,q in enumerate(p6.optimization_pairs) if q[0]==pr[0] and 'reflect' in str(q)])
