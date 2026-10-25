"""Ruggedness dial: one SCHEMATIC toy landscape (illustrative, not measured) with five knobs, plus cold-start descents.
The same formula drives out/ruggedness-dial.html (keep the two in step). x in [-1.6, 1.6], y in [-1, 1], lower is better.
Knobs: osc (wave physics: phases enter as e^{i phi}), sharp (cavity finesse), walls (hard power limits),
switches (hidden discrete choices, 0..4), over (overparameterisation), sym (a mirror symmetry)."""
import numpy as np

EXT = (1.6, 1.0)
DEF = dict(osc=0.0, sharp=0.0, walls=0.0, switches=0, over=0.0, sym=0)

def airy(phi, F):
    """Fabry-Perot resonance 1/(1 + F sin^2(phi/2)), rescaled to 0..1 (1 on resonance)."""
    a = 1.0 / (1.0 + F * np.sin(phi / 2) ** 2); lo = 1.0 / (1.0 + F)
    return (a - lo) / (1 - lo)

def sig(u): return 1.0 / (1.0 + np.exp(-np.clip(u, -40, 40)))

SW = [(0.35, 0.25), (1.95, -0.35), (1.05, 0.55), (2.6, -0.1)]   # switch lines: (angle, offset)

def h(x, y, p):
    x = np.asarray(x, float); y = np.asarray(y, float)
    if p.get('sym'): x = np.sqrt(x * x + 0.004)                    # mirror copy: h(-x, y) = h(x, y)
    flat = 1 - p['over']                                    # extra dimensions open paths around barriers
    z = 0.42 * (((x - 0.25) / 1.45) ** 2 + ((y + 0.1) / 0.95) ** 2)  # the smooth bowl
    ph1 = (2.0 + 10.0 * p['osc']) * x + 0.7; ph2 = (2.0 + 10.0 * p['osc']) * 1.25 * y + 0.3
    for i in range(int(np.ceil(p['switches']))):                   # each switch: a ridge, and it moves the resonances
        a, d = SW[i]; k = min(1.0, p['switches'] - i); s = sig((x * np.cos(a) + y * np.sin(a) - d) / 0.035)
        z = z + k * flat * (0.4 * 4 * s * (1 - s) + 0.10 * s * (1 if i % 2 else -1))
        ph1 = ph1 + 2.4 * k * s; ph2 = ph2 + 1.6 * k * s
    F = 10 ** (0.3 + 3.0 * p['sharp'])
    r1, r2 = airy(ph1, F), 1 - p.get('c2', 1.0) * (1 - airy(ph2, F))   # c2 < 1 (film only): the second cavity fades in
    env = 0.25 + 1.3 * np.exp(-((x - 0.55) ** 2 + (y + 0.35) ** 2) / 0.12)   # a few holes are much deeper
    cups = 0.25 * (1 + np.cos(ph1)) * (2 - p.get('c2', 1.0) * (1 - np.cos(ph2)))  # the egg carton itself
    amp = min(1.0, 3.0 * p['osc']) * flat
    z = z - amp * (0.2 * cups + env * (0.75 * r1 * r2 + 0.1 * (r1 + r2)))
    if p['walls'] > 0:                                             # infeasible zones: mesas a gradient can't cross
        g = 0.55 * np.sin(2.1 * x + 0.4) * np.cos(2.7 * y - 0.2) + 0.45 * np.sin(3.3 * y + 1.3 * x)
        thr = 1.0 - 1.5 * p['walls']; u = g - thr
        z = z + 0.5 * sig(u / 0.025) + 0.4 * np.maximum(u, 0)
    return z

def infeasible(x, y, p):
    if p['walls'] <= 0: return np.zeros_like(np.asarray(x, float), bool)
    x = np.asarray(x, float)
    if p.get('sym'): x = np.sqrt(x * x + 0.004)
    g = 0.55 * np.sin(2.1 * x + 0.4) * np.cos(2.7 * y - 0.2) + 0.45 * np.sin(3.3 * y + 1.3 * x)
    return g > 1.0 - 1.5 * p['walls']

def grad(x, y, p, e=4e-4):
    return (h(x + e, y, p) - h(x - e, y, p)) / (2 * e), (h(x, y + e, p) - h(x, y - e, p)) / (2 * e)

def descend(P, p, steps=500, lr=0.03, keep=False):
    """Plain gradient descent; the step length is capped and the cap shrinks (0.03 -> 0.001) so narrow holes hold."""
    P = np.array(P, float); out = [P.copy()]
    for k in range(steps):
        cap = 0.03 * (0.001 / 0.03) ** (k / (steps - 1))
        gx, gy = grad(P[:, 0], P[:, 1], p); st = lr * np.c_[gx, gy]
        n = np.linalg.norm(st, axis=1, keepdims=True); st *= np.minimum(1, cap / (n + 1e-12))
        P = np.clip(P - st, [-EXT[0], -EXT[1]], [EXT[0], EXT[1]])
        if keep: out.append(P.copy())
    return np.array(out) if keep else P

def best(p, n=(641, 401)):
    """Global best by grid search, polished by descent from the 30 lowest feasible grid points."""
    X, Y = np.meshgrid(np.linspace(-EXT[0], EXT[0], n[0]), np.linspace(-EXT[1], EXT[1], n[1]))
    Z = h(X, Y, p) + 9 * infeasible(X, Y, p); i = np.argsort(Z.ravel())[:30]
    Q = descend(np.c_[X.ravel()[i], Y.ravel()[i]], p, 300)
    return float(min(h(Q[:, 0], Q[:, 1], p).min(), Z.ravel()[i[0]]))

def starts(n, seed=0):
    r = np.random.default_rng(seed); return np.c_[r.uniform(-EXT[0], EXT[0], n), r.uniform(-EXT[1], EXT[1], n)]

def basins(Q, r=0.05):
    reps = []
    for q in Q:
        if not any(np.hypot(*(q - c)) < r for c in reps): reps.append(q)
    return len(reps)

def cold(p, n=300, seed=0, tol=0.02):
    """-> (share of cold starts that reach the best basin, distinct basins found, finals, success mask)."""
    Q = descend(starts(n, seed), p); zb = best(p); z = h(Q[:, 0], Q[:, 1], p)
    ok = (z <= zb + tol) & ~infeasible(Q[:, 0], Q[:, 1], p)
    return float(ok.mean()), basins(Q), Q, ok

# the six measured problems, each placed on the toy dial so the toy's cold-start share is near the measured one
PRESETS = [
    ('Photonic demux, 20 nm', '~25k smoothed pixels', 1.00, 'no room', dict(osc=0.15, sharp=0.0, walls=0.0, switches=0, over=0.807)),
    ('Quantum-optics graphs (PyTheus-type)', 'dozens', 0.84, 'no', dict(osc=0.26, sharp=0.1, walls=0.0, switches=0, over=0.612)),
    ('Photonic demux, 40 nm', '6.4k', 0.82, 'yes (benchmark grid)', dict(osc=0.2, sharp=0.12, walls=0.23, switches=0, over=0.655)),
    ('esQueranto quantum light', '19', 0.53, 'yes, strongly', dict(osc=0.38, sharp=0.2, walls=0.2, switches=0, over=0.425)),
    ('Synthetic market', '84', 0.02, 'yes', dict(osc=0.7, sharp=0.6, walls=0.3, switches=2, over=0.085)),
    ('Interferometers, deep basin', '~190', 0.0, 'yes, decisively', dict(osc=0.75, sharp=0.95, walls=0.6, switches=3, over=0.0)),
]

if __name__ == '__main__':
    for name, _, meas, _, q in PRESETS:
        p = dict(DEF, **q); s, nb, _, _ = cold(p, 300)
        print(f'{name:40s} measured {meas:4.0%}  toy {s:4.0%}  basins {nb}')
