"""Approach explainer, shared model: the SCHEMATIC 1-D landscape of report Fig. 1 (figures.py `landscape`, illustrative,
not measured) and deterministic ball motion on it. Both visual directions (ex_flat, ex_table) draw from these numbers."""
import functools
import numpy as np

X0, X1 = 0.0, 8.0
DEEP = 5.55                                  # the narrow, deepest valley
TRAP = 1.22                                  # the shallow valley the cold-open ball settles in

def L(x):
    x = np.asarray(x, float)
    return (0.45 * np.sin(1.3 * x) + 0.28 * np.sin(3.1 * x + 1) + 0.12 * np.sin(7.3 * x + 2)
            - 1.35 * np.exp(-(x - 5.55) ** 2 / 0.018) - 0.15 * np.exp(-(x - 3.1) ** 2 / 0.05))

def dL(x, e=1e-4): return (L(x + e) - L(x - e)) / (2 * e)

def roll(x0, steps, lr=0.012, mu=0.86, lr_end=None):
    """Heavy-ball descent along the curve, one sample per step; lr decays linearly to lr_end if given."""
    x, v, out = float(x0), 0.0, [float(x0)]
    for k in range(steps):
        a = lr if lr_end is None else lr + (lr_end - lr) * k / max(steps - 1, 1)
        v = mu * v - a * float(dL(x)); x = min(max(x + v, X0 + 0.02), X1 - 0.02); out.append(x)
    return np.array(out)

def at(path, s):
    s = min(max(s, 0.0), len(path) - 1); i = min(int(s), len(path) - 2); k = s - i
    return path[i] * (1 - k) + path[i + 1] * k

# ---------------------------------------------------------------- scene 1: the trap
@functools.lru_cache(None)
def trap():
    """The first ball, and 120 re-runs from nearby starts that all end in the same shallow valley."""
    rng = np.random.default_rng(120)
    reruns = []
    while len(reruns) < 120:
        p = roll(TRAP + rng.normal(0, 0.28), 90)
        if abs(p[-1] - TRAP) < 0.05: reruns.append(p)
    return roll(1.65, 90), reruns

# ---------------------------------------------------------------- scene 2: the audition
N_START, KEEP = 219, (96, 32, 16)            # report Fig. 1 and Sec. 2: three successive-halving rounds
ROUND_STEP = (14, 28, 42)                    # rank after this many steps (schematic)

@functools.lru_cache(None)
def audition():
    """219 starts spread over the landscape; after each round the deepest KEEP[r] continue.
    Returns paths (219, 61), cut round per ball (3 = survivor)."""
    rng = np.random.default_rng(2026)
    x0 = np.sort(rng.uniform(0.15, 7.85, N_START)); rng.shuffle(x0)
    paths = np.stack([roll(x, 60, lr=0.005, mu=0.55) for x in x0])
    alive = np.ones(N_START, bool); cut = np.full(N_START, 3)
    for r, (keep, s) in enumerate(zip(KEEP, ROUND_STEP)):
        idx = np.where(alive)[0]; order = idx[np.argsort(L(paths[idx, s]))]
        out = order[keep:]; alive[out] = False; cut[out] = r
    return paths, cut

# ---------------------------------------------------------------- scene 3: leader and annealing copy
SPLIT_X = 5.40                               # where the committed lineage sits when it splits (on the valley wall)

@functools.lru_cache(None)
def split(n=26):
    """Leader: constant stride, keeps hopping across the floor. Copy: stride decays to zero, settles at the bottom.
    Positions per step (n + 1 each); strides are drawn as arcs between consecutive positions."""
    lead = [SPLIT_X]; copy = [SPLIT_X]
    for k in range(n):
        side = -1 if k % 2 else 1
        lead.append(DEEP + side * (0.075 + 0.015 * np.sin(k * 1.7)))        # overshoots: lands on alternate walls
        amp = 0.14 * (1 - (k + 1) / n) ** 1.6
        copy.append(DEEP + side * amp)                                       # shrinking stride, ends at the bottom
    return np.array(lead), np.array(copy)
