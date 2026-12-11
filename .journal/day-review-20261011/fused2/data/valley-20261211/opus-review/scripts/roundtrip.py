import sys, json; sys.path.insert(0,'/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026')
import numpy as np, jax
from lab.valley.evaluator import make_objective, Evaluator
rows={json.loads(l)['case']:json.loads(l) for l in open('/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.journal/day-review-20261011/fused2/data/st1-20261128/starts.jsonl')}
r=rows[sys.argv[1]]
obj,_=make_objective(r['topology_seed'],'difo'); ch=Evaluator(obj,np.sqrt(2.)).chart
x=np.asarray(r['best_bounded']); x2=np.asarray(ch.batch_forward(ch.inverse(x)[None]))[0]
props=np.array([p[1] if isinstance(p[0],str) else 'length' for p in obj.optimization_pairs])
names=np.array([p[0] if isinstance(p[0],str) else 'grp' for p in obj.optimization_pairs])
d=x2-x
for q in sorted(set(props)):
    m=props==q; i=np.argmax(np.abs(d[m])); print(q,'max|dx| %.3e at x=%.15g -> %.15g'%(np.abs(d[m]).max(),x[m][i],x2[m][i]))
X=[x,x2]
for q in ['tuning','reflectivity','length','mass','power','db','angle']:
    m=props==q; z=x.copy(); z[m]=x2[m]; X.append(z)
# tuning only on centers (beamsplitters) vs mirrors
m=(props=='tuning')&np.char.startswith(names.astype(str),'center'); z=x.copy(); z[m]=x2[m]; X.append(z)
m=(props=='tuning')&~np.char.startswith(names.astype(str),'center'); z=x.copy(); z[m]=x2[m]; X.append(z)
obj.start_logging(); X=np.array(X); L=[]
for i in range(0,len(X),4): L+=list(np.asarray(obj.vmap_value_and_grad_aux(X[i:i+4])[0]))
for n,l in zip(['orig','roundtrip','tuning','refl','length','mass','power','db','angle','bs-tuning','mirror-tuning'],L): print(n,'%.9f'%l)
