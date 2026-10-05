"""Fixed diagonal Adam continuation and component differential proposals."""
import numpy as np
from lab.block_basin_method.space import Space as PhysicalSpace, merit


class Space(PhysicalSpace):
    def gradient(self, unit, physical_gradient):
        jacobian = np.broadcast_to(self.b-self.a, unit.shape).copy()
        jacobian[...,self.log] *= self.decode(unit)[...,self.log]
        return np.asarray(physical_gradient)*jacobian


def update(x, m, v, age, gradient, progress):
    """The counter belongs to the trajectory, including admitted children."""
    g = np.asarray(gradient).copy()
    g[~np.isfinite(g)] = 0.
    g[((x<=0)&(g>0))|((x>=1)&(g<0))] = 0.
    norm = np.linalg.norm(g,axis=1,keepdims=True)
    g *= np.minimum(1.,1./(norm+1e-12))
    age = age+1
    m = .9*m+.1*g; v = .999*v+.001*g*g
    rate = .02*(1.-.9*np.clip(progress,0,1))
    delta = rate*(m/(1.-.9**age[:,None]))/(np.sqrt(v/(1.-.999**age[:,None]))+1e-8)
    return np.clip(x-delta,0,1),m,v,age


def proposals(points, scores, groups, rng):
    """Four distinct targets; the incumbent cannot be displaced."""
    incumbent = int(np.argmin(scores))
    targets = np.argsort(scores,kind='stable')[::-1]
    targets = targets[targets!=incumbent][:4]
    children, donors, masks = [], [], []
    for target in targets:
        available = np.flatnonzero(np.arange(len(points))!=target)
        abc = rng.choice(available,3,replace=False)
        mutant = np.clip(points[abc[0]]+.5*(points[abc[1]]-points[abc[2]]),0,1)
        selected = rng.random(len(groups))<.5
        selected[int(rng.integers(len(groups)))] = True
        mask = np.zeros(points.shape[1],bool)
        for group,keep in zip(groups,selected):
            if keep: mask[group] = True
        children.append(np.where(mask,mutant,points[target]))
        donors.append(abc); masks.append(mask)
    return targets,np.asarray(children),np.asarray(donors),np.asarray(masks),incumbent


def select(parent, child, targets, parent_scores, child_scores):
    accepted = np.isfinite(child_scores)&(child_scores<parent_scores[targets])
    after = {key:value.copy() for key,value in parent.items()}
    for key in after: after[key][targets[accepted]] = child[key][accepted]
    scores = parent_scores.copy(); scores[targets[accepted]] = child_scores[accepted]
    return after,scores,accepted
