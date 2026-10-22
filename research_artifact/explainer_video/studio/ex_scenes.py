"""Approach explainer, test scenes: each scene is a pure function t -> State. The two visual directions render the same
State (ex_flat: flat diagram, ex_table: tabletop 3D), so a comparison shows only the look, not a different story.
Captions are scratch narration (to judge pacing); the final cut replaces them with voice."""
import math
from dataclasses import dataclass, field
import numpy as np
from core import clamp, lerp, ph, out_cubic, inout_cubic, inout_sine, out_expo, OURS, SIGNAL, STONE, PAPER
import ex_curve as E

FULL = (-0.1, 8.1, -1.45, 0.95)

@dataclass
class State:
    view: tuple = FULL                       # (x0, x1, y0, y1) in landscape units
    draw: float = 1.0                        # curve reveal 0..1 (left to right)
    deep: float = 0.0                        # SIGNAL tint on the deepest ground 0..1
    balls: list = field(default_factory=list)   # (x, lift, rgb, alpha, radius_px, hollow)
    ruts: list = field(default_factory=list)    # (xa, xb, alpha): worn stretches of the curve
    arcs: list = field(default_factory=list)    # (x0, x1, rgb, alpha): one step as a hop
    hud: list = field(default_factory=list)     # callables (canvas, P) on top; P(x, lift) -> screen point
    lens: tuple = None                       # (cx, cy, R, view, k): magnifier with its own view
    caption: str = ''

def vlerp(a, b, k): return tuple(lerp(p, q, k) for p, q in zip(a, b))

def fit(xa, xb, pad=0.25, top=0.9):
    xs = np.linspace(xa, xb, 200); y = E.L(xs); h = y.max() - y.min()
    return (xa, xb, y.min() - pad * h, y.max() + top * h)

def cap(t, cues):
    for t0, t1, s in cues:
        if t0 <= t < t1: return s
    return ''

# ---------------------------------------------------------------- 1. the trap (12 s)
def trap(t):
    import ex_hud as U
    path, reruns = E.trap()
    near = fit(0.45, 2.0, pad=0.5, top=0.7); s = State(view=vlerp(near, FULL, inout_cubic(ph(t, 8.2, 2.2))))
    s.draw = out_cubic(ph(t, 0.0, 1.0)); s.deep = ph(t, 9.2, 1.2)
    f = ph(t, 1.0, 0.45)
    if f > 0:
        x = E.at(path, (t - 1.45) * 30) if f >= 1 else path[0]
        s.balls.append((x, (1 - f ** 2) * 0.9, OURS, 1.0, 16, False))
    n = int(round(120 * clamp((t - 4.8) / 3.0) ** 1.6)) if t > 4.8 else 0
    for p in reruns[:n]: s.ruts.append((p.min(), p.max(), 0.06))
    if t > 4.8: s.hud.append(lambda c, P: U.counter_big(c, f'Experiment {max(n, 1)}', t, 4.8))
    if t > 9.6: s.hud.append(lambda c, P: U.pointer(c, P, E.DEEP, 'Never visited', t, 9.8))
    s.caption = cap(t, [(0.3, 4.6, 'Gradient descent rolls downhill into the nearest valley…'),
                        (4.6, 8.2, '…and 120 experiments later, it is still there.'),
                        (8.2, 12.5, 'The deep valleys were somewhere else all along.')])
    return s

# ---------------------------------------------------------------- 2. the audition (14 s)
RATE = 6.0                                   # steps per second while rolling

def drop_time(i): return 0.4 + 2.4 * ((i * 37) % E.N_START) / E.N_START

def round_time(r): return 0.4 + 2.4 + 0.45 + E.ROUND_STEP[r] / RATE

def audition(t):
    import ex_hud as U
    paths, cut = E.audition(); s = State(view=FULL, deep=1.0)
    rnd = sum(t >= round_time(r) for r in range(3))
    for i in range(E.N_START):
        td = drop_time(i); f = ph(t, td, 0.45)
        if f <= 0: continue
        r = cut[i]; tc = round_time(r) if r < 3 else 1e9
        st = max(0.0, (min(t, tc) - td - 0.45) * RATE)
        x = E.at(paths[i], st); dead = t >= tc
        if dead:
            k = ph(t, tc, 0.6); s.balls.append((x, -0.08 * k, STONE, lerp(0.9, 0.12, k), 7, True))
        else:
            s.balls.append((x, (1 - f ** 2) * 1.2 if f < 1 else 0.0, OURS, 1.0, 8 if rnd < 3 else 11, False))
    s.hud.append(lambda c, P: U.bracket(c, (219, 96, 32, 16), rnd, t, 0.2))
    s.caption = cap(t, [(0.3, 3.3, 'So: drop 219 balls, all over the map.'),
                        (3.3, 10.6, 'Let each roll a few steps. The shallow ones are out.'),
                        (10.6, 14.5, 'Three rounds later, 16 are left, and they all sit deep.')])
    return s

# ---------------------------------------------------------------- 3. leader and annealing copy (14 s)
HOP = 0.36                                   # seconds per step

def leader_copy(t):
    import ex_hud as U
    lead, copy = E.split(); s = State(view=fit(5.05, 6.05, pad=0.15, top=0.35), deep=1.0)
    t0 = 1.6; n = (t - t0) / HOP
    if t < t0:
        s.balls.append((E.SPLIT_X, 0.0, OURS, 1.0, 18, False))
    else:
        k = int(min(max(n, 0), len(lead) - 2)); f = min(max(n - k, 0), 1) if n < len(lead) - 1 else 1.0
        for path, rgb in ((lead, OURS), (copy, SIGNAL)):
            for j in range(max(0, k - 5), k + 1 if f >= 1 else k):
                s.arcs.append((path[j], path[j + 1], rgb, 0.18 + 0.12 * (j == k - 1)))
            x0, x1 = path[k], path[k + 1]; xx = lerp(x0, x1, inout_sine(f))
            lift = abs(x1 - x0) * 0.9 * math.sin(math.pi * f)
            s.balls.append((xx, lift, rgb, 1.0, 18, False))
        amp = (1 - min(k + f, len(lead) - 1) / (len(lead) - 1)) ** 1.6
        s.hud.append(lambda c, P: U.stride_bars(c, 1.0, amp, t, t0 + 0.4))
        s.hud.append(lambda c, P: U.tags(c, P, (lead[k], copy[k]), t, t0 + 0.2))
    if t > 10.6:
        s.lens = (1480, 520, 220, fit(5.47, 5.63, pad=0.3), out_cubic(ph(t, 10.6, 0.6)))
        s.hud.append(lambda c, P: U.verdict(c, t, 11.4))
    s.caption = cap(t, [(0.3, 4.6, 'At three quarters, the leader splits into two.'),
                        (4.6, 10.6, 'The leader keeps its stride. The copy shortens it, step by step.'),
                        (10.6, 14.5, 'The copy ends deeper. By a hair, but in 12 of 13 runs.')])
    return s

SCENES = [('trap', trap, 12.5), ('audition', audition, 14.5), ('split', leader_copy, 14.5)]
