"""Interior-box geometry and evaluated-state bookkeeping for sixteen chains."""
import numpy as np

CHAINS = 16
EPS = 1e-12
HISTORY = 8
ALPHA_MIN, ALPHA_MAX = 1e-6, 1e2
CAP = .05
EVENTS = (3600., 5400., 7200., 9000., 10800.)
LIFETIME = 3600.


def coordinates(x):
    """Default sigmoid only; compute at the actual, possibly external, start."""
    x = np.asarray(x, dtype=float)
    with np.errstate(over='raise', invalid='raise', divide='raise'):
        positive = x >= 0
        u = np.empty_like(x)
        u[positive] = 1. / (1. + np.exp(-x[positive]))
        exp = np.exp(x[~positive])
        u[~positive] = exp / (1. + exp)
    if not np.isfinite(u).all() or np.any((u <= 0.) | (u >= 1.)):
        raise ValueError('sigmoid Jacobian is zero or nonfinite')
    return u


def normalized_gradient(x, gradient):
    u = coordinates(x)
    g = np.asarray(gradient, dtype=float)
    if g.shape != u.shape or not np.isfinite(g).all():
        raise ValueError('nonfinite or misaligned projected gradient')
    with np.errstate(over='raise', invalid='raise', divide='raise'):
        out = g / (u * (1. - u))
    if not np.isfinite(out).all():
        raise ValueError('nonfinite normalized gradient')
    return u, out


def state(starts, birth):
    x = np.asarray(starts, dtype=float).copy()
    if x.ndim != 2 or x.shape[0] != CHAINS or not x.shape[1] or not np.isfinite(x).all():
        raise ValueError('projected search needs sixteen finite starts')
    return dict(x=x, alpha=np.ones(CHAINS), rejection_floor=np.full(CHAINS, 1e-16),
        initialized=np.zeros(CHAINS, bool),
        previous_u=np.zeros_like(x), previous_g=np.zeros_like(x), pending=np.zeros(CHAINS, bool),
        history=np.full((CHAINS, HISTORY), np.nan), history_count=np.zeros(CHAINS, int),
        history_position=np.zeros(CHAINS, int), birth=np.full(CHAINS, float(birth)),
        best_loss=np.full(CHAINS, np.inf), best_penalty=np.full(CHAINS, np.inf),
        best_feasible=np.zeros(CHAINS, bool), best_valid=np.zeros(CHAINS, bool))


def copy(s):
    return {k: v.copy() for k, v in s.items()}


def snapshot(**states):
    return {f'{name}_{key}': value.copy() for name, s in states.items() for key, value in s.items()}


def remember(s, loss, selected):
    for i in np.flatnonzero(selected):
        s['history'][i, s['history_position'][i]] = loss[i]
        s['history_position'][i] = (s['history_position'][i] + 1) % HISTORY
        s['history_count'][i] = min(HISTORY, s['history_count'][i] + 1)


def observe(s, result):
    loss, penalty = np.asarray(result.loss), np.asarray(result.penalty)
    feasible = np.asarray(result.feasible, dtype=bool)
    if any(value.shape != (CHAINS,) for value in (loss, penalty, feasible)):
        raise ValueError('projected auxiliary shape differs')
    valid = np.isfinite(np.where(feasible, loss, penalty))
    merit = np.where(feasible, loss, penalty)
    old = np.where(s['best_feasible'], s['best_loss'], s['best_penalty'])
    improve = valid & (~s['best_valid'] | (feasible & ~s['best_feasible']) |
        ((feasible == s['best_feasible']) & (merit < old)))
    s['best_loss'][improve] = loss[improve]
    s['best_penalty'][improve] = penalty[improve]
    s['best_feasible'][improve] = feasible[improve]
    s['best_valid'][improve] = True


def propose(s, result):
    u, g = normalized_gradient(s['x'], result.grad)
    finite_loss = np.isfinite(result.loss)
    if not finite_loss.all():
        raise ValueError('nonfinite current projected objective')
    remember(s, np.asarray(result.loss), s['history_count'] == 0)
    for i in range(CHAINS):
        if not s['initialized'][i]:
            largest = float(np.max(np.abs(g[i])))
            s['alpha'][i] = .02 / largest if largest else 1.
            s['rejection_floor'][i] = min(1e-16, s['alpha'][i])
            s['initialized'][i] = True
        elif s['pending'][i]:
            delta, change = u[i] - s['previous_u'][i], g[i] - s['previous_g'][i]
            with np.errstate(over='raise', invalid='raise', divide='raise'):
                sy, ss = np.sum(delta * change), np.sum(delta * delta)
                if sy > 0:
                    s['alpha'][i] = np.clip(ss / sy, ALPHA_MIN, ALPHA_MAX)
        s['pending'][i] = False
    if not np.isfinite(s['alpha']).all() or np.any(s['alpha'] <= 0):
        raise ValueError('invalid projected step size')
    with np.errstate(over='raise', invalid='raise', divide='raise'):
        proposal = np.clip(u - s['alpha'][:, None] * g, EPS, 1. - EPS)
    displacement = proposal - u
    displacement /= np.maximum(1., np.max(np.abs(displacement), axis=1) / CAP)[:, None]
    proposal = np.clip(u + displacement, EPS, 1. - EPS)
    moving = np.any(g != 0., axis=1)
    # Exact zero-gradient native starts stay untouched, even outside the tiny strip.
    proposal[~moving] = u[~moving]
    trial = s['x'].copy()
    trial[moving] = np.log(proposal[moving]) - np.log1p(-proposal[moving])
    displacement = proposal - u
    return trial, u, g, displacement


def admit(s, trial, u, g, displacement, result):
    reference = np.array([np.max(s['history'][i, :s['history_count'][i]]) for i in range(CHAINS)])
    with np.errstate(over='raise', invalid='raise'):
        threshold = reference + 1e-4 * np.sum(g * displacement, axis=1)
    accepted = np.isfinite(result.loss) & (result.loss <= threshold)
    moving = np.any(displacement != 0., axis=1)
    s['x'][accepted] = trial[accepted]
    s['previous_u'][accepted] = u[accepted]
    s['previous_g'][accepted] = g[accepted]
    s['pending'][accepted] = moving[accepted]
    s['alpha'][~accepted] = np.maximum(s['rejection_floor'][~accepted], s['alpha'][~accepted]*.5)
    remember(s, np.asarray(result.loss), accepted)
    return accepted


def initial_usage(starts, candidates, merits):
    if candidates.ndim != 2 or candidates.shape[1] != starts.shape[1] or merits.shape != (len(candidates),):
        raise ValueError('projected initial pool dimensions differ')
    if not np.isfinite(candidates).all():
        raise ValueError('nonfinite projected initial pool')
    used = np.zeros(len(candidates), bool)
    for point in starts:
        used |= np.all(candidates == point, axis=1)
    return used


def restart(s, candidates, merits, used, elapsed):
    eligible = np.flatnonzero(elapsed - s['birth'] >= LIFETIME)
    if len(eligible) < 4:
        return None
    order = sorted(eligible, key=lambda i: (bool(s['best_valid'][i]), bool(s['best_feasible'][i]),
        -float(s['best_loss'][i] if s['best_feasible'][i] else s['best_penalty'][i]), int(i)))
    slots = np.asarray(order[:4], int)
    choices = np.argsort(merits, kind='stable')
    choices = choices[~used[choices] & np.isfinite(merits[choices])][:4]
    if len(choices) != 4:
        raise ValueError('insufficient unused finite native restart points')
    before = copy(s)
    new = state(s['x'], elapsed)
    new['x'][slots] = candidates[choices]
    for key in s:
        s[key][slots] = new[key][slots]
    used[choices] = True
    evidence = snapshot(before=before, after=s)
    evidence.update(slots=slots, candidate_indices=choices, used=used.copy())
    return evidence
