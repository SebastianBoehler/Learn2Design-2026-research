import sys, json; sys.path.insert(0,'/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026')
import numpy as np
from lab.valley.evaluator import make_objective, Evaluator
from lab.valley.starts import make_starts, FUSED
seed=int(sys.argv[1])
obj,_=make_objective(seed,'difo'); ch=Evaluator(obj,np.sqrt(2.)).chart
pairs=obj.optimization_pairs; b=np.asarray(obj.bounds)
S,lin,_=make_starts(FUSED/'data/assets/lib-v6.json',obj._problem.topology_string,pairs,b,48)
S2=np.asarray(ch.batch_forward(ch.inverse(S)))
props=np.array([p[1] if isinstance(p[0],str) else 'length' for p in pairs])
obj.start_logging()
def ev(X):
    out=[]
    for i in range(0,len(X),4):
        L,G,A=obj.vmap_value_and_grad_aux(X[i:i+4]); out+=list(zip(np.asarray(A['sensitivity_loss']),np.asarray(L),np.asarray(A['is_feasible'])))
    return np.array(out)
a,c=ev(S),ev(S2)
wrapped=(np.abs(S2-S)>1e-6).sum(1)
for i in range(48): print(i,lin[i]['donor_loss'],'x: %.4f'%a[i,1],'chart: %.4f'%c[i,1],'wrapped',wrapped[i])
print('median loss x %.3f chart %.3f; best x %.3f chart %.3f; |diff|>0.01: %d/48'%(np.median(a[:,1]),np.median(c[:,1]),a[:,1].min(),c[:,1].min(),(np.abs(a[:,1]-c[:,1])>.01).sum()))
