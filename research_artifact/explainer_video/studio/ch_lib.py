"""Chapters 10-11 (October work): the donor library on the schematic terrain, the measured ladder, the first-hour race."""
import math, functools
import numpy as np
import skia
from core import *
import data as D
from base import *
from s3d import visible, path3
from ch3d import TE, lab3, dot3
from ch3d_b import draw_terrain, ter_cam, tex_path, walker, head, sub_path
from parts import glyph, layout_cells, axis_y, panel, dotc, spread
import terrain as TR

# ======================================================================== CH 10 · a library of deep starts
@functools.lru_cache(maxsize=None)
def transplant_path():
    return TR.descend((0.66, -0.58), steps=60, lr=0.009, seed=21)

@functools.lru_cache(maxsize=None)
def audition():
    """SCHEMATIC audition: 22 transplant drops, a short descent each; lock = ends in the deep basin."""
    rng = np.random.default_rng(1010)
    starts = list(rng.uniform(-0.9, 0.9, (18, 2))) + [np.array(TR.VA) + rng.normal(0, 0.16, 2) for _ in range(4)]
    out = []
    for k, st in enumerate(starts):
        st = np.array(st); st[0] = max(st[0], TR.wall_x(st[1]) + 0.06)
        p = TR.descend(tuple(st), steps=28, lr=0.010, seed=40 + k)
        out.append((p, bool(np.hypot(*(p[-1] - np.array(TR.VA))) < 0.2)))
    return out

def keys10():
    return [(CH_START[10], 20, 46, 5.1, 0, 0, 0.05), (S('k2'), -5, 50, 5.0, 0, 0, 0.05),
            (S('k3'), -30, 42, 4.6, 0.2, -0.1, 0.05), (S('k4'), -55, 48, 5.0, 0, 0, 0.05), (S('k5'), -80, 46, 5.2, 0, 0, 0.05)]

LIB_ROWS, LIB_COLS, LIB_P = 20, 40, 13

def library(c, t, a):
    n = int(count(t, S('k2') + 0.6, 2.6, D.Q['library_entries']))
    x0, y0 = MX, 476
    rng = np.random.default_rng(800)
    shade = rng.uniform(0.35, 1.0, LIB_ROWS * LIB_COLS)
    for k in range(min(n, LIB_ROWS * LIB_COLS)):
        i, j = divmod(k, LIB_COLS)
        rect(c, x0 + j * LIB_P, y0 + i * LIB_P, LIB_P - 3, LIB_P - 3, mix(STONE, PAPER, shade[k] - 0.35), a=a * 0.9)
    bignum(c, f'{n}', MX, 440, t, S('k2') + 0.4, S('k3') - 0.3, size=80)
    sub(c, f'deep designs  ·  from {D.Q["library_topologies"]} layouts', MX + 210, 430, t, S('k2') + 1.0, S('k3') - 0.3, size=24)

def transplant_card(c, t, a):
    donor = layout_cells(7, lasers=2); target = layout_cells(19, lasers=2)
    match = [k for k in range(9) if donor[k] and target[k]]
    kk = out_cubic(ph(t, S('k3') + 0.3, 0.6))
    glyph(c, MX + 110, 560, 50, donor, a * kk)
    glyph(c, MX + 470, 560, 50, target, a * kk, lit=match[:int(count(t, S('k3') + 1.4, 1.6, len(match)) + 0.999)])
    text(c, 'DONOR · DEEP ON ITS LAYOUT', MX + 110, 670, 'mono', 14, STONE, alpha=a * kk, align='center', tracking=1)
    text(c, 'NEW LAYOUT', MX + 470, 670, 'mono', 14, STONE, alpha=a * kk, align='center', tracking=1)
    for q, k in enumerate(match):   # settings fly along matching parts
        i, j = divmod(k, 3)
        p0 = np.array([MX + 110 + (j - 1) * 50, 560 + (i - 1) * 50]); p1 = p0 + [360, 0]
        f = ph(t, S('k3') + 1.4 + q * 0.35, 0.9, inout_cubic)
        if 0 < f < 1:
            p = p0 + (p1 - p0) * f; arc = -math.sin(math.pi * f) * 60
            circle(c, p[0], p[1] + arc, 5, PAPER, a=a)
    sub(c, 'copy the settings  →  let the optimizer re-tune', MX, 730, t, S('k3') + 3.0, S('k4') - 0.3, size=24, rgb=PAPER)

def rotations(c, t, a):
    cells = layout_cells(7, lasers=2)
    xs = [1010, 1250, 1490, 1730]; y = 470
    for q in range(4):
        tin = S('k5') + 0.4 + q * 0.9
        k = out_cubic(ph(t, tin, 0.8))
        if k <= 0: continue
        x = lerp(xs[max(q - 1, 0)], xs[q], k) if q else xs[0]
        rot = 90 * (q - 1 + k) if q else 0
        glyph(c, x, y, 54, cells, a, rot=rot)
        text(c, f'{90 * q}°', xs[q], y + 140, 'mono', 18, STONE, alpha=a * k, align='center', tracking=1)
    sub(c, 'same physics  ·  1 library entry → 4', 1010 - 90, 700, t, S('k5') + 3.6, S('k6') - 0.3, size=26, rgb=PAPER)

def ladder_chart(c, t, a):
    L = D.Q['ladder']
    x0, y0, x1, y1 = 880, 250, 1730, 650
    def Y(v): return lerp(y1, y0, (v + 0.65) / 1.65)
    xs = [lerp(x0 + 70, x1 - 70, i / (len(L) - 1)) for i in range(len(L))]
    panel(c, x0 - 80, y0 - 70, x1 + 80, y1 + 170, a)
    axis_y(c, x0, x1, Y, (1.0, 0.5, -0.5), a, zero_label=None)
    text(c, '0 = VOYAGER', x0 + 4, Y(0) - 10, 'mono', 14, STONE, alpha=a, tracking=1)
    r1 = D.BOARD[0]['loss']
    line(c, x0, Y(r1), x1, Y(r1), PAPER, 1.2, a * out_cubic(ph(t, S('k6') + 0.4, 0.5)), dash=(3, 6))
    text(c, f'ROUND 3 RANK 1  {r1:+.3f}', x0 + 4, Y(r1) + 26, 'mono', 14, PAPER, alpha=a, tracking=1)
    text(c, 'MEAN LOSS PER STAGE  ·  LOWER IS BETTER', x0, y0 - 34, 'mono', 14, STONE, alpha=a, tracking=1)
    shown = count(t, S('k6') + 0.5, 3.6, len(L))
    for i, (nm, when, what, v, panel_) in enumerate(L):
        k = clamp(shown - i)
        if k <= 0: break
        if i: poly(c, [(xs[i - 1], Y(L[i - 1][3])), (xs[i], Y(L[i - 1][3])), (xs[i], Y(v))], PAPER, 2.2, a, upto=out_cubic(k))
        local = panel_ != 'official'
        col = OURS if local else dotc(v)
        if local: circle(c, xs[i], Y(v), 7, col, a=a * out_cubic(k), w=2.4)
        else: circle(c, xs[i], Y(v), 7, col, a=a * out_cubic(k))
        text(c, f'{v:+.3f}', xs[i] + 14, Y(v) - 12, 'mono', 18, col if local else dotc(v), alpha=a * k, tracking=1)
        text(c, nm.upper(), xs[i], y1 + 44, 'mono', 16, PAPER, alpha=a * k, align='center', tracking=1)
        for j, l in enumerate(wrap(what, 'sans', 17, 150)):
            text(c, l, xs[i], y1 + 72 + j * 22, 'sans', 17, STONE, alpha=a * k, align='center')
    ka = a * out_cubic(ph(t, S('k6') + 4.2, 0.5))
    circle(c, x0 + 6, y1 + 140, 6, PAPER, a=ka); text(c, 'official round', x0 + 22, y1 + 146, 'sans', 17, STONE, alpha=ka)
    circle(c, x0 + 236, y1 + 140, 6, OURS, a=ka, w=2.2); text(c, 'our local 4 h re-run (different panel)', x0 + 252, y1 + 146, 'sans', 17, STONE, alpha=ka)

def ch10(c, t):
    if in_recap(t): recap_card(c, t); return
    if in_title(t): title_card(c, t); return
    a = win(t, S('k1') - 0.4, None)
    cur = cue_at(t)
    ta = a * (1 - out_cubic(ph(t, S('k5') - 0.4, 0.6)))
    if ta > 0:
        cam = ter_cam(t, keys10())
        kt = ph(t, S('k3') + 1.2, 3.2) if t >= S('k3') else 0.0
        ka = ph(t, S('k4') + 1.4, 2.6) if t >= S('k4') else 0.0
        def ov(cc, uvf):
            if 0 < kt and t < S('k4') + 0.5: tex_path(cc, uvf, sub_path(transplant_path(), kt), rgb=SIGNAL if kt >= 1 else PAPER, w=5)
            if ka > 0:
                for p, lk in audition(): tex_path(cc, uvf, sub_path(p, ka), rgb=SIGNAL if (lk and ka >= 1) else PAPER, w=3, a=0.9 if lk else 0.5)
        te = draw_terrain(c, t, cam, ov, a=ta)
        za = float(te.hw(np.array(TR.VA[0]), np.array(TR.VA[1])))
        bx, by = cam.p2(TR.VA[0], TR.VA[1], za)
        if t < S('k2') + 1.0:   # k1: the deep basin pulses, a design lifts out of it
            pk = win(t, S('k1') + 0.2, S('k2') + 0.6)
            circle(c, bx, by, 26 + 6 * math.sin(t * 4), SIGNAL, a=ta * pk, w=2)
            f = ph(t, S('k1') + 1.4, 1.8, inout_cubic)
            if f > 0:
                gx, gy = lerp(bx, MX + 110, f), lerp(by, 560, f) - math.sin(math.pi * f) * 120
                glyph(c, gx, gy, lerp(14, 34, f), layout_cells(7, lasers=2), ta * pk)
                if f >= 1: text(c, 'ONE DEEP DESIGN', MX + 110, 690, 'mono', 14, STONE, alpha=ta * pk, align='center', tracking=1)
        if S('k3') <= t < S('k4') + 0.5 and kt > 0:
            P = walker(c, cam, te, head(transplant_path(), kt), ta, rgb=SIGNAL if kt >= 1 else PAPER)
            if kt >= 1: lab3(c, cam, tuple(P), 'TRANSPLANT LOCKS', ta * win(t, S('k3') + 4.4, S('k4')), size=14, rgb=SIGNAL, dx=16)
        if t >= S('k4') + 0.2:
            drops = audition()
            for q, (p, lk) in enumerate(drops):
                dk = out_cubic(ph(t, S('k4') + 0.2 + q * 0.05, 0.7))
                xy = head(p, ka) if ka > 0 else p[0]
                z = float(te.hw(np.array(xy[0]), np.array(xy[1]))) + 0.02 + (1 - dk) * 0.7
                Pq = np.array([xy[0], xy[1], z])
                v = visible(cam, Pq[None], te.hw)[0] if dk >= 1 else 1.0
                col = SIGNAL if (lk and ka >= 1) else PAPER
                dot3(c, cam, Pq, ta * dk * max(v, 0.35) * (1 if lk or ka < 1 else 0.45), r=5.5 if lk else 4.5, rgb=col)
            if ka >= 1:
                circle(c, bx, by, 34, SIGNAL, a=ta * win(t, S('k4') + 4.0, S('k5') - 0.3), w=2)
                lab3(c, cam, (TR.VA[0], TR.VA[1], za), f'{sum(l for _, l in drops)} OF {len(drops)} LOCK', ta * win(t, S('k4') + 4.0, S('k5') - 0.3), size=14, rgb=SIGNAL, dx=44, dy=-8)
    if S('k2') - 0.2 <= t < S('k3'):
        library(c, t, a * win(t, S('k2') + 0.3, S('k3') - 0.3))
    if S('k3') <= t < S('k4'):
        transplant_card(c, t, a * win(t, S('k3') + 0.2, S('k4') - 0.3))
    if cur == 'k4': term(c, t, 'lock', 'a transplant falls into a deep basin on the new layout, and stays', S('k4') + 0.6, S('k5') - 0.3, y=560)
    if t >= S('k5') - 0.2 and t < S('k6'):
        rotations(c, t, a * win(t, S('k5'), S('k6') - 0.3))
    if t >= S('k6') - 0.2:
        ladder_chart(c, t, a * win(t, S('k6'), CH_END[10] - 0.4))
    heads = {'k1': ['Deep runs leave', 'a map behind.'], 'k2': ['A library of', 'deep designs.'], 'k3': ['Transplant,', 'then re-tune.'],
             'k4': ['Audition:', 'keep what locks.'], 'k5': ['A quarter turn,', 'four for one.'], 'k6': ['Better starts,', 'better scores.']}
    if cur in heads: cue_head(c, t, cur, heads[cur], size=56, y=250, hold_to=S('t10') if cur == 'k6' else None)
    bkey = {'k1': 'SCHMAP', 'k2': 'LIB', 'k3': 'SCHMAP', 'k4': 'SCHMAP', 'k5': 'SYM', 'k6': 'LADDER'}.get(cur, 'LADDER')
    ka_ = takeaway(c, t, 10)
    badge(c, bkey, a * (1 - ka_))

# ======================================================================== CH 11 · the first hour
TICKS = (15, 30, 60, 120, 240)

def race(c, t, a, with_c2):
    x0, y0, x1, y1 = 900, 250, 1540, 690
    def X(m): return lerp(x0, x1, math.log(m / 15) / math.log(16))
    def Y(v): return lerp(y1, y0, (min(v, 1.05) + 0.65) / 1.75)
    panel(c, x0 - 80, y0 - 60, x1 + 320, y1 + 100, a)
    axis_y(c, x0, x1, Y, (1.0, 0.5, -0.5), a, zero_label=None)
    text(c, '0 = VOYAGER', x1 - 4, Y(0) - 10, 'mono', 14, STONE, alpha=a, tracking=1, align='right')
    for m in TICKS: text(c, f'{m} min', X(m), y1 + 32, 'mono', 14, STONE, alpha=a, align='center', tracking=1)
    text(c, 'MEAN BEST LOSS SO FAR  ·  EACH DOUBLING OF TIME = SAME WIDTH', x0, y0 - 28, 'mono', 14, STONE, alpha=a, tracking=1)
    text(c, 'official checkpoints before 240 min are upper bounds', x0, y1 + 66, 'mono', 13, STONE, alpha=a * 0.85, tracking=0.5)
    sweep = 15 * 16 ** out_cubic(ph(t, S('l1') + 0.4, 3.2))
    series = [('judewallis', 'RANK 1', PAPER, None, 2.4), ('giannischalk', 'RANK 2', STONE, None, 1.6),
              ('seament', 'RANK 3', STONE, None, 1.4), ('s_boehler', 'N · OURS, SEPT', STONE if with_c2 else OURS, (8, 7), 2.2)]
    ends = []
    for pid, nm, col, dash, w in series:
        pts = [(m, v) for m, v in D.RACE_OFF[pid] if 15 <= m <= sweep + 1e-6]
        if not pts: continue
        xy = [(X(m), Y(v)) for m, v in pts]
        poly(c, xy, col, w, a, dash=dash)
        for (m, v), (x, y) in zip(pts, xy): circle(c, x, y, 4.5, dotc(v) if col == PAPER else col, a=a)
        if sweep >= 239: ends.append((xy[-1][1], f'{nm}  {pts[-1][1]:+.2f}', col))
    if with_c2:
        k = 15 * 16 ** out_cubic(ph(t, S('l2') + 0.4, 2.6))
        pts = [(m, v) for m, v in zip(D.GRID_MIN, D.C2_R3) if 15 <= m <= k]
        if len(pts) > 1:
            xy = [(X(m), Y(v)) for m, v in pts]
            poly(c, xy, OURS, 3.4, a)
            for (m, v), (x, y) in zip(pts, xy): circle(c, x, y, 4.5, OURS, a=a)
            if k >= 239: ends.append((xy[-1][1], f'C2 · OUR LIBRARY  {pts[-1][1]:+.2f}', OURS))
    ys = spread([e[0] for e in ends], gap=25)
    for (y_, lab, col), yy in zip(ends, ys):
        line(c, x1 + 6, y_, x1 + 18, yy, col, 1, a * 0.6)
        text(c, lab, x1 + 24, yy + 6, 'mono', 14, col, alpha=a, tracking=1)

def lock_bars(c, t, a):
    x0, y0, x1, y1 = 920, 290, 1600, 640
    def Y(v): return lerp(y0, y1, -v / 0.45)
    panel(c, x0 - 90, y0 - 80, x1 + 120, y1 + 120, a)
    axis_y(c, x0, x1, Y, (-0.1, -0.2, -0.3, -0.4), a, fmt='{:+.1f}')
    text(c, 'FINAL LOSS AT 4 H, BY WHEN THE RUN FIRST LOCKED', x0, y0 - 44, 'mono', 14, STONE, alpha=a, tracking=1)
    for i, (lab, n, v) in enumerate(D.Q['lock_buckets']):
        k = out_cubic(ph(t, S('l3') + 0.6 + i * 0.5, 0.8))
        x = lerp(x0 + 90, x1 - 90, i / 2)
        rect(c, x - 60, Y(0), 120, Y(v * k) - Y(0), SIGNAL, a=a * (0.85 - 0.2 * i))
        text(c, f'{v:+.3f}', x, Y(v * k) + 30, 'mono', 20, PAPER, alpha=a * k, align='center', tracking=1)
        text(c, f'lock {lab}', x, y1 + 46, 'sans', 20, PAPER, alpha=a * k, align='center')
        text(c, f'{n} runs', x, y1 + 72, 'mono', 14, STONE, alpha=a * k, align='center', tracking=1)

def slide(c, t, a):
    x0, y0, x1, y1 = 920, 280, 1600, 650
    def X(m): return lerp(x0, x1, math.log(m / 10) / math.log(18))
    def Y(v): return lerp(y0, y1, -v / 0.36)
    panel(c, x0 - 90, y0 - 80, x1 + 160, y1 + 110, a)
    axis_y(c, x0, x1, Y, (-0.1, -0.2, -0.3), a, fmt='{:+.1f}')
    text(c, 'MEDIAN BEST LOSS AFTER THE LOCK  ·  LOG-TIME AXIS', x0, y0 - 44, 'mono', 14, STONE, alpha=a, tracking=1)
    pts = D.Q['post_lock']
    for i, (m, _) in enumerate(pts): text(c, f'+{m} min' if i == 0 else f'+{m}', X(m), y1 + 34, 'mono', 14, STONE, alpha=a, align='center', tracking=1)
    k = out_cubic(ph(t, S('l4') + 0.4, 2.2))
    fit = [(X(m), Y(pts[0][1] - 0.05 * math.log2(m / 10))) for m in np.geomspace(10, 180, 30)]
    poly(c, fit, STONE, 1.4, a * k, dash=(5, 6))
    poly(c, [(X(m), Y(v)) for m, v in pts], PAPER, 2.6, a, upto=k)
    for i, (m, v) in enumerate(pts):
        kk = clamp(k * len(pts) - i)
        circle(c, X(m), Y(v), 6, SIGNAL, a=a * kk)
        text(c, f'{v:+.2f}', X(m), Y(v) - 16, 'mono', 15, PAPER, alpha=a * kk, align='center', tracking=1)
    text(c, '≈ −0.05 PER DOUBLING OF TIME', x1, y0 + 20, 'mono', 16, PAPER, alpha=a * k, align='right', tracking=1)

def ch11(c, t):
    if in_recap(t): recap_card(c, t); return
    if in_title(t): title_card(c, t); return
    a = win(t, S('l1') - 0.4, None)
    cur = cue_at(t)
    if t < S('l3'):
        race(c, t, a * win(t, S('l1') - 0.2, S('l3') - 0.3), with_c2=t >= S('l2'))
    elif t < S('l4'):
        lock_bars(c, t, a * win(t, S('l3'), S('l4') - 0.3))
        sub(c, f'median first lock: {D.Q["median_first_lock_min"]:.0f} min after hand-over', MX, 470, t, S('l3') + 1.2, S('l4') - 0.3, size=24)
    else:
        slide(c, t, a * win(t, S('l4'), CH_END[11] - 0.4))
    heads = {'l1': ['Thirty minutes', 'in.'], 'l2': ['Same layouts,', 'our library.'], 'l3': ['Lock early,', 'end deep.'], 'l4': ['Then progress', 'slows.']}
    if cur in heads: cue_head(c, t, cur, heads[cur], size=60, hold_to=S('t11') if cur == 'l4' else None)
    if cur == 'l2':
        sub(c, 'local A100 re-run · official evaluation is H100', MX, 470, t, S('l2') + 1.0, S('l3') - 0.3, size=22)
    bkey = {'l1': 'OFF', 'l2': 'R3LOCAL', 'l3': 'LOCKS', 'l4': 'LOCKS'}.get(cur, 'LOCKS')
    ka = takeaway(c, t, 11)
    badge(c, bkey, a * (1 - ka))
