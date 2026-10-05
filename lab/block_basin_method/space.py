"""Public physical chart and component-coupled search directions."""
import numpy as np

PROPERTIES = {'reflectivity','tuning','mass','length','power','db','angle'}


class Space:
    def __init__(self, bounds, pairs):
        self.lower, self.upper = np.asarray(bounds, dtype=float)
        if len(pairs) != len(self.lower) or np.any(self.upper <= self.lower):
            raise ValueError('invalid public physical bounds')
        groups, powers, props = {}, [], []
        for i,pair in enumerate(pairs):
            roles = [pair] if isinstance(pair[0],str) else pair
            names = {prop for _,prop in roles}
            if len(names) != 1 or not names <= PROPERTIES:
                raise ValueError('unsupported public property')
            prop = next(iter(names)); props.append(prop)
            component = tuple(name.removesuffix('sus') for name,_ in roles)
            groups.setdefault(component,[]).append(i)
            if prop == 'power': powers.append(i)
        self.groups = [np.asarray(g) for g in groups.values()]
        if len(powers)>1: self.groups.append(np.asarray(powers))
        self.log = np.asarray([p in ('mass','length') for p in props])
        if np.any(self.lower[self.log] <= 0):
            raise ValueError('logarithmic physical coordinates require positive bounds')
        self.a = self.lower.copy(); self.b = self.upper.copy()
        self.a[self.log] = np.log(self.a[self.log])
        self.b[self.log] = np.log(self.b[self.log])

    def encode(self, physical):
        x = np.asarray(physical,dtype=float).copy()
        x[...,self.log] = np.log(x[...,self.log])
        return np.clip((x-self.a)/(self.b-self.a),0,1)

    def decode(self, unit):
        x = self.a+np.clip(unit,0,1)*(self.b-self.a)
        x[...,self.log] = np.exp(x[...,self.log])
        return np.clip(x,self.lower,self.upper)

    def proposals(self, population, radii, step, rng):
        n,d = population.shape
        directions = np.zeros((n,d)); blocks = (step+7*np.arange(n))%len(self.groups)
        for i,block in enumerate(blocks):
            group = self.groups[block]
            # Alternate a coordinate basis sweep and coupled component directions.
            if step//len(self.groups)%2 == 0:
                group = group[[(step//(2*len(self.groups))+i)%len(group)]]
            directions[i,group] = rng.choice((-1.,1.),len(group))*radii[i,block]
        points = np.stack((population-directions,population+directions),axis=1)
        return np.clip(points,0,1),blocks


def merit(loss, feasible, violation):
    loss, feasible, violation = map(np.asarray,(loss,feasible,violation))
    finite = np.isfinite(loss)&np.isfinite(violation)
    return np.where(finite & feasible,np.arctan(loss)/np.pi,
                    np.where(finite,1+np.arctan(violation)/np.pi,np.inf))


def select(population, scores, trials, trial_scores, radii, blocks):
    picks = np.argmin(trial_scores,axis=1)
    rows = np.arange(len(population))
    improved = trial_scores[rows,picks] < scores
    after = population.copy(); values = scores.copy(); scale = radii.copy()
    after[improved] = trials[rows,picks][improved]
    values[improved] = trial_scores[rows,picks][improved]
    scale[rows,blocks] = np.clip(radii[rows,blocks]*np.where(improved,1.2,.5),1e-6,.25)
    return after,values,scale,picks,improved
