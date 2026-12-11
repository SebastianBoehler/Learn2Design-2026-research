import sys; sys.path.insert(0,'/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026')
import numpy as np
from lab.valley.step import ValleyStep
from lab.valley.lanes import Lane, Sample
rng=np.random.default_rng(0)
D=40
Qt,_=np.linalg.qr(rng.normal(size=(D,D)))
h=10.0**np.linspace(-2,10,D)
def f(y):
    z=Qt.T@y; q=.5*np.sum(h*z*z)+.25*np.sum(z**4)+1e-12
    return np.log(q),Qt@(h*z+z**3)/q
for mode in ("secular","fresh"):
    lane=Lane(0,np.ones(D),ValleyStep(D,mode),np.random.default_rng(1),0.)
    acc=0
    for k in range(3000):
        q=lane.propose(); v,g=f(q.y)
        a,_=lane.consume(q,Sample(q.y,v,g,v,0.,True),k); acc+=bool(a)
    V=lane.step.vectors
    print(mode,'f=%.4f'%lane.current.loss,'acc',acc,'orth %.1e'%np.abs(V.T@V-np.eye(D)).max(),'radius %.2e'%lane.radius)
