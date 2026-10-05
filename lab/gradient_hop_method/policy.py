"""Projected Polak-Ribiere directions and component basin proposals."""
import numpy as np
from lab.block_basin_method.space import Space as PhysicalSpace, merit


class Space(PhysicalSpace):
    def gradient(self, unit, physical_gradient):
        jacobian = np.broadcast_to(self.b-self.a, unit.shape).copy()
        jacobian[...,self.log] *= self.decode(unit)[...,self.log]
        return np.asarray(physical_gradient)*jacobian


def directions(points, gradients, previous_gradient, previous_direction, reset):
    g = np.asarray(gradients).copy()
    g[((points<=0)&(g>0))|((points>=1)&(g<0))] = 0
    denominator = np.einsum('ij,ij->i',previous_gradient,previous_gradient)
    numerator = np.einsum('ij,ij->i',g,g-previous_gradient)
    beta = np.divide(numerator,denominator,out=np.zeros(len(g)),where=denominator>1e-30)
    beta = np.where(reset,0,np.clip(beta,0,10))
    direction = -g+beta[:,None]*previous_direction
    direction[((points<=0)&(gradients>0))|((points>=1)&(gradients<0))] = 0
    direction[((points<=0)&(direction<0))|((points>=1)&(direction>0))] = 0
    slope = np.einsum('ij,ij->i',g,direction)
    invalid = (~np.isfinite(direction).all(axis=1))|(slope>=0)
    direction[invalid] = -g[invalid]
    largest = np.max(np.abs(direction),axis=1)
    direction *= np.divide(.05,largest,out=np.ones(len(g)),where=largest>.05)[:,None]
    direction[~np.isfinite(direction)] = 0
    return direction,g,beta


def acceptable(old_loss, old_merit, gradient, displacement, loss, score):
    slope = np.einsum('ij,ij->i',gradient,displacement)
    return (np.isfinite(loss)&np.isfinite(score)&(score<old_merit)
            &(slope<0)&(loss<=old_loss+1e-4*slope))


def hop(points, scores, groups, serial, rng):
    incumbent = int(np.argmin(scores))
    eligible = np.flatnonzero(np.arange(len(points))!=incumbent)
    slot = int(eligible[np.argmax(scores[eligible])])
    donor = int(rng.integers(len(points)))
    block = serial%len(groups)
    radius = (.05,.15,.35)[serial%3]
    candidate = points[donor].copy()
    group = groups[block]
    candidate[group] = np.clip(candidate[group]+rng.choice((-1.,1.),len(group))*radius,0,1)
    return slot,incumbent,donor,block,radius,candidate
