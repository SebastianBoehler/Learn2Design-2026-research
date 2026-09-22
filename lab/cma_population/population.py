"""Exact ask/tell adaptation and a fixed-distribution allocation control."""
import hashlib
import numpy as np
from .protocol import CMA_VERSION, ISLANDS, POPULATION, SIGMA


def centers(candidates, merits):
    candidates, merits = np.asarray(candidates), np.asarray(merits)
    if candidates.ndim!=2 or len(merits)!=len(candidates) or not np.isfinite(candidates).all():
        raise ValueError('invalid initial population')
    shortlist=np.argsort(merits,kind='stable')[:64]
    if len(shortlist)<ISLANDS or not np.isfinite(merits[shortlist]).all():
        raise ValueError('not enough finite screening candidates')
    values=candidates[shortlist]
    chosen=[0];distance=np.linalg.norm(values-values[0],axis=1)
    while len(chosen)<ISLANDS:
        distance[chosen]=-np.inf
        j=int(np.argmax(distance));chosen.append(j)
        distance=np.minimum(distance,np.linalg.norm(values-values[j],axis=1))
    return values[chosen].copy()


class Population:
    def __init__(self, means, method, seed):
        import cma
        if cma.__version__!=CMA_VERSION or method not in ('C','U'):
            raise ValueError('unregistered CMA version or method')
        self.method=method
        self.means=np.asarray(means,dtype=float).copy()
        if self.means.shape[0]!=ISLANDS or not np.isfinite(self.means).all():
            raise ValueError('invalid island centers')
        self.rng=[np.random.RandomState(seed+i) for i in range(ISLANDS)]
        self.strategies=[]
        if method=='C':
            for i,mean in enumerate(self.means):
                self.strategies.append(cma.CMAEvolutionStrategy(mean,SIGMA,dict(
                    popsize=POPULATION,seed=np.nan,randn=self.rng[i].randn,
                    verbose=-9,verb_log=0)))
        self.pending={}

    def ask(self,island):
        if island in self.pending or not 0<=island<ISLANDS:
            raise ValueError('unpaired ask or invalid island')
        points=(np.asarray(self.strategies[island].ask()) if self.method=='C' else
                self.means[island]+SIGMA*self.rng[island].randn(POPULATION,self.means.shape[1]))
        if points.shape!=(POPULATION,self.means.shape[1]) or not np.isfinite(points).all():
            raise ValueError('nonfinite proposal population')
        self.pending[island]=points.copy()
        return points

    def tell(self,island,points,fitness):
        original=self.pending.pop(island)
        np.testing.assert_array_equal(points,original)
        fitness=np.asarray(fitness,dtype=float)
        if fitness.shape!=(POPULATION,) or not np.isfinite(fitness).all():
            raise ValueError('nonfinite proposal fitness')
        if self.method=='C':self.strategies[island].tell(original.tolist(),fitness.tolist())

    def summary(self):
        return [dict(mean=np.asarray(s.mean).tolist(),sigma=float(s.sigma),
                     covariance_sha256=hashlib.sha256(np.asarray(s.C).tobytes()).hexdigest())
                for s in self.strategies]
