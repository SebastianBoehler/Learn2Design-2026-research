"""Four independent DE/rand/1/bin populations in native unbounded coordinates."""
import numpy as np
from .protocol import POPULATION,ISLANDS,SIGMA


class DifferentialEvolution:
    def __init__(self,centers,method,seed):
        if method!='D' or len(centers)!=ISLANDS:raise ValueError('invalid DE setup')
        self.centers=np.asarray(centers);self.rng=[np.random.RandomState(seed+i) for i in range(ISLANDS)]
        self.pop=[None]*ISLANDS;self.fitness=[None]*ISLANDS;self.pending={};self.history=[]

    def ask(self,island):
        if type(island) is not int or not 0<=island<ISLANDS or island in self.pending:
            raise ValueError('invalid island or unconsumed proposal')
        rng=self.rng[island];d=self.centers.shape[1]
        if self.pop[island] is None:
            points=self.centers[island]+SIGMA*rng.randn(POPULATION,d)
            donors=np.full((POPULATION,3),-1);mask=np.ones_like(points,dtype=bool)
        else:
            parent=self.pop[island]
            donors=np.stack([rng.choice(np.delete(np.arange(POPULATION),i),3,replace=False)
                             for i in range(POPULATION)])
            mutant=parent[donors[:,0]]+.5*(parent[donors[:,1]]-parent[donors[:,2]])
            mask=rng.rand(POPULATION,d)<.9
            mask[np.arange(POPULATION),rng.randint(d,size=POPULATION)]=True
            points=np.where(mask,mutant,parent)
        self.pending[island]=(points.copy(),donors,mask)
        return points

    def tell(self,island,points,fitness):
        expected,donors,mask=self.pending.pop(island)
        fitness=np.asarray(fitness)
        if not np.array_equal(expected,points) or fitness.shape!=(POPULATION,) or not np.isfinite(fitness).all():
            raise ValueError('invalid DE response')
        accept=np.ones(POPULATION,dtype=bool) if self.pop[island] is None else fitness<=self.fitness[island]
        if self.pop[island] is None:
            self.pop[island]=points.copy();self.fitness[island]=fitness.copy()
        else:
            self.pop[island][accept]=points[accept];self.fitness[island][accept]=fitness[accept]
        self.history.append(dict(donors=donors,crossover=mask,accepted=accept,
                                 population=self.pop[island].copy(),fitness=self.fitness[island].copy()))

    def summary(self):
        return dict(strategy='rand1bin',mutation=.5,crossover=.9,updating='deferred',
                    islands=ISLANDS,population=POPULATION)

    def arrays(self):
        return {key:np.stack([r[key] for r in self.history]) for key in self.history[0]}
