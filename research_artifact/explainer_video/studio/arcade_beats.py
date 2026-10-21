"""Ball-game trailer, part 4: one frame per time t. Beat order and timing come from arcade_script (CUT=full|method).
Everything drawn is SCHEMATIC except the on-screen counts and results (sources: out/arcade-trailer-sources.md)."""
import math, functools
import numpy as np
import skia
from core import clamp, lerp, ph, out_cubic, inout_cubic, inout_sine, out_expo, mix, argb
import arcade_world as A
import arcade_hud as U
import arcade_script as S
from arcade_world import W, H, CYAN, ORANGE, PINK, WHITE, BG

WIDE = (-10, 52, 4.3, 0.0, 0.12, -0.05)
OPEN_CAM = (-20, 46, 1.7, A.START[0] + 0.05, A.START[1] + 0.2, A.wz(*A.START))
ZOOM = (-10, 62, 1.25, A.D[0], A.D[1], float(A.wz(*A.D)))
GHOST = (176, 170, 158)
CUTS = (0.20, 0.44, 0.68)                   # audition rounds, as fractions of the audition beat

def beat_span(name):
    for b, t0, t1 in S.BEATS:
        if b == name: return t0, t1
    return None

def cue_local(cid, beat):
    return S.cue_start(cid) - beat_span(beat)[0] if cid in S.CUE_T else 99.0

# ---------------------------------------------------------------- precomputed motion
@functools.lru_cache(None)
def opener():
    p0 = np.array(A.START) + (0.22, 0.17)
    rng = np.random.default_rng(120)        # 120 re-runs that all end in the same valley (the narrowing)
    reruns = [A.roll(np.array(A.START) + rng.normal(0, 0.16, 2), 60, lr=0.003, seed=k) for k in range(160)]
    reruns = [r for r in reruns if np.hypot(*(r[-1] - A.START)) < 0.1][:120]
    return A.roll(p0, 90, lr=0.0035), reruns

@functools.lru_cache(None)
def timing():
    P, paths, cut_round, final, lead = A.field()
    rng = np.random.default_rng(7); perm = rng.permutation(len(P))
    land = 0.9 + 3.4 * np.argsort(perm) / len(P)          # drop-beat seconds at which each ball lands
    return land

def field_state(T_drop):
    """Ball positions at time T since the drop beat began: (xy, step, state) with state 0 alive, r+1 cut in round r."""
    P, paths, cut_round, final, lead = A.field(); land = timing()
    a0, a1 = beat_span('audition'); d0 = beat_span('drop')[0]
    cutT = [a0 - d0 + f * (a1 - a0) for f in CUTS]
    out = []
    for i in range(len(P)):
        s = max(0.0, T_drop - land[i] - 0.55) * 7.0
        r = cut_round[i]
        if r < 3 and T_drop >= cutT[r]: s = min(s, max(0.0, cutT[r] - land[i] - 0.55) * 7.0)
        out.append(min(s, A.STEPS))
    return np.array(out), cutT

def draw_field(c, cam, T, lit_k=0.0, keep=(), dim_all=0.0, tail=14):
    """All 219 balls: falling from the library, rolling, flickering out when cut, then ghosts."""
    P, paths, cut_round, final, lead = A.field(); land = timing()
    steps, cutT = field_state(T)
    xy = np.array([A.at(paths[i], steps[i]) for i in range(len(P))])
    scr, P3 = A.screen(cam, xy); vis = A.visible(cam, P3)
    for i in np.argsort(-cam.project(P3)[2]):
        fall = ph(T, land[i], 0.55)
        if fall <= 0: continue
        r = cut_round[i]; dead = r < 3 and T >= cutT[r]
        a = vis[i]
        if dead:
            k = T - cutT[r]
            a *= (0.35 + 0.65 * (math.sin(k * 60) > 0)) if k < 0.45 else 0.4
            col = GHOST; a *= 0.7
        else:
            col = CYAN
        if keep and not dead: a *= 1 - lit_k
        if dead: a *= 1 - 0.8 * lit_k
        a *= 1 - dim_all
        if a <= 0.01: continue
        if fall < 1:                                       # falling: a vertical light streak from above
            z = lerp(1.2, P3[i, 2], fall ** 2)
            top = cam.project(np.array([[*xy[i], min(1.2, z + 0.35)]])); pt = cam.project(np.array([[*xy[i], z]]))
            A.trail(c, [(top[0][0], top[1][0]), (pt[0][0], pt[1][0])], col, a=0.6, w=2.5)
            A.ball(c, pt[0][0], pt[1][0], col, a=1.0, r=7.5); continue
        if not dead:
            pts, _ = A.screen(cam, A.sub(paths[i], steps[i], tail)); A.trail(c, pts, col, a=a * 0.9)
        A.ball(c, *scr[i], col, a=a, r=5.0 if dead else 7.5, core=not dead)

def lit_fn(k):
    def f(x, y):
        g = np.maximum(np.exp(-((x - A.D[0]) ** 2 + (y - A.D[1]) ** 2) / 0.09), np.exp(-((x - A.B[0]) ** 2 + (y - A.B[1]) ** 2) / 0.12))
        return 1 - k * (1 - np.clip(g * 1.6, 0, 1))
    return f

# ---------------------------------------------------------------- beats
def b_open(c, lt, dur, ov):
    path, reruns = opener(); cam = A.cam(*OPEN_CAM)
    A.wire(c, cam)
    v0b = cue_local('v0b', 'open'); card0, card1 = v0b - 1.8, v0b - 0.2
    if lt >= card1:                                        # 120 experiments later: a worn groove, same valley
        for k, rp in enumerate(reruns):
            pts, _ = A.screen(cam, rp); A.trail(c, pts, CYAN, a=0.5, w=2)
        pts, _ = A.screen(cam, path[-1:]); A.ball(c, *pts[-1], CYAN, r=12)
    else:
        f = ph(lt, 0.3, 0.5); s = clamp((lt - 0.8) * 22, 0, len(path) - 1)
        if f > 0:
            p = A.at(path, s); z = lerp(0.9, float(A.wz(*p)) + 0.022, f ** 2) if f < 1 else float(A.wz(*p)) + 0.022
            pt = cam.project(np.array([[*p, z]]))
            if f >= 1:
                pts, _ = A.screen(cam, A.sub(path, s, 26)); A.trail(c, pts, CYAN, w=4)
            A.ball(c, pt[0][0], pt[1][0], CYAN, r=12)
    def hud(c):
        U.card(c, ['120 experiments later'], lt, card0, card1, size=110)
        if lt >= card1: U.headline(c, 'Experiment 120: same valley', 120, 160, lt, card1 + 0.1, size=84, align='left')
    ov.append(hud)

def b_drop(c, lt, dur, ov):
    k = inout_cubic(ph(lt, 0.0, 1.8)); cam = A.cam_lerp(OPEN_CAM, WIDE, k)
    A.wire(c, cam)
    path, _ = opener(); pts, _ = A.screen(cam, path[-1:]); A.ball(c, *pts[-1], mix(CYAN, GHOST, k), r=6, core=k < 0.5)
    draw_field(c, cam, lt)
    ov.append(lambda c: U.library(c, lt, 0.5, a=1 - ph(lt, dur - 0.6, 0.5)))

def b_audition(c, lt, dur, ov):
    cam = A.cam(*WIDE); T = lt + (beat_span('audition')[0] - beat_span('drop')[0])
    A.wire(c, cam); draw_field(c, cam, T)
    rnd = sum(lt >= f * dur for f in CUTS)
    def hud(c):
        U.headline(c, f'Round {min(rnd + 1, 3)} of 3' if rnd < 3 else 'Sixteen left', 120, 170, lt, 0.2, size=88, align='left')
        U.counter(c, (219, 96, 32, 16), rnd, 120, 270, lt, 0.4, size=72)
    ov.append(hud)

def b_commit(c, lt, dur, ov):
    P, paths, cut_round, final, lead = A.field()
    tc = 0.38 * dur; k = out_cubic(ph(lt, tc, 0.6)); cam = A.cam(*WIDE)
    A.wire(c, cam, lit=lit_fn(k))
    T = lt + (beat_span('commit')[0] - beat_span('drop')[0])
    draw_field(c, cam, T, lit_k=k, keep=tuple(lead))
    rings = []
    for j, i in enumerate(lead):
        hop = 0.06 * math.sin(math.pi * clamp((lt - tc) / 0.5)) if lt > tc else 0
        p = paths[i, -1]; pt = cam.project(np.array([[*p, float(A.wz(*p)) + 0.022 + hop]]))
        rings.append((pt[0][0], pt[1][0], j))
        if k > 0: A.ball(c, pt[0][0], pt[1][0], ORANGE if j == 0 else CYAN, a=k, r=11)
    frac = lerp(0.18, 0.33, out_cubic(clamp(lt / tc)))
    def hud(c):
        U.budget_bar(c, frac, lt, 0.0, marks=((0.33, 'Commit'), (0.75, 'Split')))
        U.flash(c, lt, tc, a=0.35)
        for x, y, j in rings:
            U.ring(c, x, y, lt, tc + 0.1, ORANGE if j == 0 else CYAN, r1=110); U.ring(c, x, y, lt, tc + 0.3, ORANGE if j == 0 else CYAN, r1=110)
            U.headline(c, 'Fresh momentum', x, y - 52, lt, tc + 0.35, size=40, align='center', family='sans')
    ov.append(hud)

def b_split(c, lt, dur, ov):
    tz = 1.6; k = inout_cubic(ph(lt, 0.0, tz))
    if lt < tz:
        cam = A.cam_lerp(WIDE, ZOOM, k); A.wire(c, cam, lit=lit_fn(1.0))
        p = A.D; pt = cam.project(np.array([[*p, float(A.wz(*p)) + 0.03]])); A.ball(c, pt[0][0], pt[1][0], ORANGE, r=12)
    else:
        cam = A.cam(*ZOOM); hl = lambda x, y: A.h(x + A.D[0], y + A.D[1])
        A.wire(c, cam, nx=90, ny=90, hfun=hl, ext=(0.42, 0.42), off=A.D, key='zoom')
        tau = lt - tz; u = np.array([0.94, 0.34])
        n, f = divmod(tau / 0.55, 1.0)                      # leader: fixed stride, hops across the floor ridges
        sgn = 1 if int(n) % 2 == 0 else -1
        xl = A.D + u * 0.075 * sgn * math.cos(math.pi * f); zl = 0.035 * math.sin(math.pi * f)
        xc = A.D + u * 0.075 * math.cos(math.pi * tau / 0.55) * math.exp(-tau / 1.3)   # copy: step size decays
        for p, lift, col in ((xl, zl, CYAN), (xc, 0.0, ORANGE)):
            pt = cam.project(np.array([[*p, float(A.wz(*p)) + 0.02 + lift]])); A.ball(c, pt[0][0], pt[1][0], col, r=14)
        ov.append(lambda c: (U.step_bar(c, 'Leader: step size', 1.0, 120, 820, CYAN, a=ph(lt, tz + 0.3, 0.3)),
                             U.step_bar(c, 'Annealing copy: step size', math.exp(-tau / 1.3), 120, 920, ORANGE, a=ph(lt, tz + 0.3, 0.3))))
    frac = lerp(0.33, 0.75, out_cubic(clamp(lt / tz)))
    v4b = cue_local('v4b', 'split')
    def hud(c):
        U.budget_bar(c, frac, lt, 0.0, marks=((0.33, 'Commit'), (0.75, 'Split')))
        U.flash(c, lt, tz, a=0.6)
        U.badge(c, 'Copy wins 12 of 13', 'by 0.007 on average', W - 520, 300, lt, v4b + 0.3)
    ov.append(hud)

def b_speed(c, lt, dur, ov):
    P, paths, *_ = A.field()
    cam = A.cam(-10 + 6 * lt / dur, 52, 4.7, 0, 0.3, -0.05); A.wire(c, cam)
    tp = 1.5; s = clamp((lt - tp - 0.3) / 1.8, 0, 1) * A.STEPS
    if lt > tp + 0.3:
        for i in range(len(P)):
            pts, _ = A.screen(cam, A.sub(paths[i], s, 45)); A.trail(c, pts, CYAN, a=0.6, w=2.2)
            A.ball(c, *pts[-1], CYAN, r=6)
    def hud(c):
        U.speed_lines(c, lt, ph(lt, tp, 0.3) * (1 - ph(lt, dur - 1.0, 0.8)))
        U.token(c, W / 2, 470, lt, '', a=ph(lt, 0.2, 0.3) * (1 - ph(lt, tp, 0.15)))
        U.ring(c, W / 2, 470, lt, tp, CYAN, r1=420, dur=0.9)
        U.headline(c, '13–21× faster solver', W / 2, 170, lt, tp + 0.1, size=88)
        U.headline(c, 'Same method and clock, about 5× the evaluations: −0.419 → −0.497', W / 2, 250, lt, tp + 1.4, size=36, rgb=U.SOFT, family='sans')
    ov.append(hud)

@functools.lru_cache(None)
def world(k):
    rng = np.random.default_rng(100 + k)
    wells = [(rng.uniform(-1.3, 1.3), rng.uniform(-0.75, 0.75), rng.uniform(0.18, 0.3), rng.uniform(0.18, 0.3), rng.uniform(0.3, 0.8)) for _ in range(6)]
    wells[0] = wells[0][:4] + (1.2,); ph_ = rng.uniform(0, 6, 3)
    def hk(x, y):
        z = 0.22 * np.sin(2.3 * x + ph_[0]) * np.cos(2.0 * y - ph_[1]) + 0.1 * np.sin(4.7 * x - 3.1 * y + ph_[2])
        for cx, cy, sx, sy, d in wells: z = z - d * np.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
        return z
    return hk, wells[0][:2]

def b_worlds(c, lt, dur, ov):
    cols, rows, tw, th = 7, 4, 250, 190; x0 = W / 2 - cols * tw / 2 + tw / 2; y0 = 300
    done = 0
    for k in range(26):
        r, q = divmod(k, cols); off = (cols - 5) / 2 if r == 3 else 0
        cx, cy = x0 + (q + off) * tw, y0 + r * th
        a = out_cubic(ph(lt, 0.1 + 0.03 * k, 0.4))
        if a <= 0: continue
        hk, best = world(k); cam = A.Camera(-10, 52, 4.4, target=(0, 0, -0.1), fov=30, cx=cx, cy=cy, scale=0.135)
        td = 0.9 + 0.17 * k; f = ph(lt, td, 0.45)
        A.wire(c, cam, nx=30, ny=20, hfun=hk, alpha=a, key=('w', k))
        if f > 0:
            z1 = float(hk(*best)) * A.ZS + 0.03; z = lerp(1.0, z1, f ** 2)
            pt = cam.project(np.array([[*best, z]])); A.ball(c, pt[0][0], pt[1][0], CYAN, r=7)
            done += f >= 1
    def hud(c):
        U.headline(c, f'{done} of 26 frequency bands', W / 2, 150, lt, 0.2, size=76)
        U.headline(c, "deeper than GraviTune's best design · preliminary", W / 2, 1040, lt, 0.9 + 0.17 * 26, size=36, rgb=U.SOFT, family='sans')
    ov.append(hud)

def b_end(c, lt, dur, ov):
    cam = A.cam(-10 + 4 * lt / dur, 52, 4.3, 0, 0.12, -0.05)
    A.wire(c, cam, lit=lit_fn(0.85))
    pt = cam.project(np.array([[*A.D, float(A.wz(*A.D)) + 0.03]])); A.ball(c, pt[0][0], pt[1][0], CYAN, r=11)
    v7 = cue_local('v7', 'end')
    def hud(c):
        c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=argb(BG, 0.72)))
        for i, s in enumerate(('Drop wide.', 'Keep the deep ones.', 'Go to the bottom.')):
            U.headline(c, s, W / 2, 380 + i * 120, lt, v7 + i * 0.9, size=104)
        U.headline(c, 'Learn2Design 2026 · donor transplants and committed refinement', W / 2, 820, lt, v7 + 3.0, size=36, rgb=U.SOFT, family='sans')
    ov.append(hud)

DRAW = dict(open=b_open, drop=b_drop, audition=b_audition, commit=b_commit, split=b_split, speed=b_speed, worlds=b_worlds, end=b_end)

def frame(t):
    b, lt, dur = S.beat_at(t)
    s = A.surface(); ov = []
    with s as c: DRAW[b](c, lt, dur, ov)
    A.bloom(s)
    with s as c:
        for f in ov: f(c)
        fin = min(clamp(t / 0.4), clamp((S.TOTAL - t) / 0.6))           # fade from and to black
        if fin < 1: c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=argb(BG, 1 - fin)))
    return s.makeImageSnapshot()
