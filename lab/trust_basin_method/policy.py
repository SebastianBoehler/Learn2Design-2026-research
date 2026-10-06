"""Fixed measured acceptance, limited-memory curvature and bounded proposals."""
import math
import numpy as np

CHAINS, MEMORY = 16, 6
LIMIT = 24.
INITIAL_RADIUS, MIN_RADIUS, MAX_RADIUS = .05, 1e-6, .2


def dot(a, b):
    try:
        return math.fsum(float(x)*float(y) for x, y in zip(a, b))
    except (ValueError, OverflowError):
        return math.nan


def admissible_pair(s, y):
    """Reject unusable secants without accepting overflow or near orthogonality."""
    sm, ym = float(np.max(abs(s))), float(np.max(abs(y)))
    if not (np.isfinite(s).all() and np.isfinite(y).all() and sm > 0 and ym > 0):
        return False
    sn, yn = s/sm, y/ym
    sy, yy = dot(s,y), dot(y,y)
    return (np.isfinite(sy) and np.isfinite(yy) and yy > 0 and sy > 0
            and dot(sn,yn) > 1e-10*math.sqrt(dot(sn,sn)*dot(yn,yn)))


def encode(physical, bounds):
    lower, upper = np.asarray(bounds, dtype=float)
    u = np.clip((physical-lower)/(upper-lower),1./(1.+math.exp(LIMIT)),
                1.-1./(1.+math.exp(LIMIT)))
    return np.log(u/(1.-u))


def new_state(x, loss, gradient):
    n, d = x.shape
    return dict(x=x.copy(),loss=loss.copy(),gradient=gradient.copy(),
        s=np.zeros((n,MEMORY,d)),y=np.zeros((n,MEMORY,d)),
        count=np.zeros(n,dtype=np.int64),radius=np.full(n,INITIAL_RADIUS),
        failures=np.zeros(n,dtype=np.int64),age=np.zeros(n,dtype=np.int64))


def direction_models(state):
    result, resets = [], []
    for i,g in enumerate(state['gradient']):
        q = g.copy(); alphas = []; count = int(state['count'][i])
        reset = any(not admissible_pair(state['s'][i,j],state['y'][i,j]) for j in range(count))
        if reset: count = 0
        for j in range(count-1,-1,-1):
            s,y = state['s'][i,j],state['y'][i,j]
            alpha = dot(s,q)/dot(s,y); alphas.append(alpha); q -= alpha*y
        scale = 1.
        if count:
            s,y = state['s'][i,count-1],state['y'][i,count-1]
            scale = dot(s,y)/dot(y,y)
        r = scale*q
        for j,alpha in zip(range(count),reversed(alphas)):
            s,y = state['s'][i,j],state['y'][i,j]
            r += s*(alpha-dot(y,r)/dot(s,y))
        direction = -r
        # A non-descent secant model is discarded for this proposal.
        slope = dot(g,direction)
        if not np.isfinite(direction).all() or not np.isfinite(slope) or (np.any(g) and slope>=0):
            direction = -g.copy()
            reset = True
        magnitude = float(np.max(np.abs(direction)))
        if magnitude > state['radius'][i]: direction *= state['radius'][i]/magnitude
        result.append(direction); resets.append(reset)
    return np.asarray(result), np.asarray(resets,dtype=bool)


def directions(state):
    return direction_models(state)[0]


def proposal(state):
    return np.clip(state['x']+directions(state),-LIMIT,LIMIT)


def healthy(loss, gradient, feasible):
    return np.asarray(feasible)&np.isfinite(loss)&np.isfinite(gradient).all(axis=1)


def initial_selection(points, loss, gradient, feasible):
    eligible = np.flatnonzero(healthy(loss,gradient,feasible)&np.any(gradient != 0,axis=1))
    chosen = []
    for index in eligible[np.argsort(loss[eligible],kind='stable')]:
        if not any(np.array_equal(points[index],points[old]) for old in chosen):
            chosen.append(int(index))
        if len(chosen) == CHAINS: break
    if len(chosen) != CHAINS:
        raise ValueError('fewer than16 distinct feasible starts with finite nonzero gradients')
    return np.asarray(chosen,dtype=np.int64)


def advance(state, trial, loss, gradient, feasible):
    after = {key:value.copy() for key,value in state.items()}
    accepted = np.zeros(len(trial),dtype=bool)
    curvature = np.zeros(len(trial),dtype=bool)
    valid = healthy(loss,gradient,feasible)
    _, resets = direction_models(state)
    for i in np.flatnonzero(resets):
        after['s'][i] = 0; after['y'][i] = 0; after['count'][i] = 0
    for i in range(len(trial)):
        s = trial[i]-state['x'][i]
        predicted = -dot(state['gradient'][i],s)
        improvement = state['loss'][i]-loss[i]
        accepted[i] = valid[i] and predicted>0 and improvement>0 and improvement>=1e-4*predicted
        if not accepted[i]:
            after['radius'][i] = max(MIN_RADIUS,state['radius'][i]*.5)
            after['failures'][i] += 1
            continue
        y = gradient[i]-state['gradient'][i]
        curvature[i] = admissible_pair(s,y)
        if curvature[i]:
            count = int(after['count'][i])
            if count == MEMORY:
                after['s'][i,:-1] = state['s'][i,1:]
                after['y'][i,:-1] = state['y'][i,1:]
                count -= 1
            after['s'][i,count],after['y'][i,count] = s,y
            after['count'][i] = count+1
        after['x'][i],after['loss'][i],after['gradient'][i] = trial[i],loss[i],gradient[i]
        after['failures'][i] = 0; after['age'][i] += 1
        ratio = improvement/predicted
        if ratio>.75: after['radius'][i] = min(MAX_RADIUS,state['radius'][i]*2.)
    return after,accepted,curvature


def renewal_targets(state):
    # The separately measured global archive protects the incumbent, not its live slot.
    stalled = [i for i in range(len(state['x'])) if
               (state['failures'][i]>=32 or not np.any(state['gradient'][i]))]
    return np.asarray(sorted(stalled,key=lambda i:(-state['failures'][i],-state['loss'][i],i))[:2],dtype=np.int64)


def renew(state, targets, points, loss, gradient, feasible):
    after = {key:value.copy() for key,value in state.items()}
    valid = healthy(loss,gradient,feasible)
    for j,i in enumerate(targets):
        if not valid[j]: continue
        after['x'][i],after['loss'][i],after['gradient'][i] = points[j],loss[j],gradient[j]
        after['s'][i] = 0; after['y'][i] = 0; after['count'][i] = 0
        after['radius'][i] = INITIAL_RADIUS; after['failures'][i] = 0; after['age'][i] = 0
    return after,valid
