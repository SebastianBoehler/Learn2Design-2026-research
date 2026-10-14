"""Chapters 1-4: the 2D foundation chapters."""
import math
import numpy as np
import skia
from core import *
import data as D
from base import *

STG = (820, 190, 1800, 700)   # right stage box for 2D visuals

# ======================================================================== CH 1
def ch1(c, t):
    if t < TITLE_W[1][0]:
        k = out_expo(ph(t, 0.3, 0.9)); ko = inout_cubic(ph(t, TITLE_W[1][0] - 0.45, 0.45))
        text(c, 'Learn2Design', W / 2, 500 + (1 - k) * 40, 'serif', 120, PAPER, alpha=k * (1 - ko), align='center')
        text(c, 'A LESSON FROM ZERO · HOW THE SEARCH FOR A BETTER DETECTOR WORKS', W / 2, 590, 'mono', 22, STONE,
             alpha=out_cubic(ph(t, 0.8, 0.6)) * (1 - ko), align='center', tracking=3)
        return
    if in_title(t): title_card(c, t); return
    cx, cy = 1300, 450
    # a1: black hole pair + ripples
    if t < S('a2') - 0.05:
        a = win(t, S('a1') - 0.3, S('a2') - 0.4)
        lt = t - S('a1')
        for k in range(9):
            r = ((lt * 95 + k * 70) % 630)
            circle(c, cx, cy, 40 + r, PAPER, a=a * 0.55 * (1 - r / 630) ** 1.3, w=1.6)
        R = 34 * (1 - 0.35 * clamp(lt / 7)); om = 2.4 + 2.0 * clamp(lt / 7)
        ang = om * lt + 0.9 * lt * lt * 0.12
        for sgn in (1, -1):
            x = cx + sgn * R * math.cos(ang); y = cy + sgn * R * math.sin(ang)
            circle(c, x, y, 13, PAPER, a=a); circle(c, x, y, 20, PAPER, a=a * 0.25, w=1.2)
        label(c, 'TWO BLACK HOLES', cx, cy + 300, t, S('a1') + 0.6, S('a2') - 0.4, size=LS, align='center')
        cue_head(c, t, 'a1', ['Colliding black holes', 'shake space itself.'])
        term(c, t, 'gravitational wave', 'a ripple of space itself, spreading out from violent events far away', S('a1') + 2.4, S('a2') - 0.4)
        badge(c, 'STD', a)
        return
    # a2 / a3 / t1: breathing grid + ring
    a = win(t, S('a2') - 0.3, None)
    lt = t - S('a2')
    amp = 0.13 * (1 - 0.985 * out_cubic(ph(t, S('a3') + 0.8, 2.2)))
    w = math.sin(lt * 2 * math.pi * 0.55) * amp
    sp = 52
    for i in range(-6, 7):
        xs = cx + i * sp * (1 + w)
        line(c, xs, cy - 5 * sp * (1 - w), xs, cy + 5 * sp * (1 - w), HAIR if i else STONE, 1.2, a)
    for j in range(-5, 6):
        ys = cy + j * sp * (1 - w)
        line(c, cx - 6 * sp * (1 + w), ys, cx + 6 * sp * (1 + w), ys, HAIR if j else STONE, 1.2, a)
    for k in range(20):
        th = k / 20 * 2 * math.pi
        circle(c, cx + 150 * math.cos(th) * (1 + w), cy + 150 * math.sin(th) * (1 - w), 6, PAPER, a=a)
    label(c, 'STRETCH  ↔', cx + 6 * sp + 20, cy + 6, t, S('a2') + 0.8, S('a3') + 1.2, size=LS, rgb=STONE)
    label(c, 'SQUEEZE  ↕', cx - 60, cy - 5 * sp - 20, t, S('a2') + 1.2, S('a3') + 1.2, size=LS, rgb=STONE)
    label(c, 'HUGELY EXAGGERATED', cx, cy + 5 * sp + 50, t, S('a2') + 0.6, S('a3') + 0.6, size=LS - 2, rgb=STONE, align='center')
    if t < S('a3') - 0.05:
        cue_head(c, t, 'a2', ['Space stretches one way,', 'squeezes the other.'])
    else:
        cue_head(c, t, 'a3', ['Far smaller', 'than an atom.'], hold_to=S('t1'))
        k = out_cubic(ph(t, S('a3') + 1.0, 0.8))
        y = cy + 5 * sp + 50
        line(c, cx - 6 * sp, y, cx - 6 * sp + 12 * sp * k, y, PAPER, 2, a * k)
        for xx in (cx - 6 * sp, cx + 6 * sp): line(c, xx, y - 10, xx, y + 10, PAPER, 2, a * k)
        label(c, 'DETECTOR ARM · KILOMETRES LONG', cx, y + 40, t, S('a3') + 1.2, None, size=LS, rgb=PAPER, align='center')
        label(c, 'CHANGE IN LENGTH · FAR SMALLER THAN AN ATOM', cx, y + 74, t, S('a3') + 1.6, None, size=LS, rgb=STONE, align='center')
    badge(c, 'STD', a * (1 - takeaway(c, t)))

# ======================================================================== CH 2
L_LASER, L_BS, L_EX, L_EY, L_DET = (880, 470), (1160, 470), (1720, 470), (1160, 175), (1160, 690)

def beam(c, p0, p1, a, k=1.0, phase=0.0, w=2.2):
    if k <= 0 or a <= 0: return
    x0, y0 = p0; x1, y1 = lerp(p0[0], p1[0], k), lerp(p0[1], p1[1], k)
    line(c, x0, y0, x1, y1, PAPER, w * 0.6, a * 0.35)
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color=argb(PAPER, a))
    p.setPathEffect(skia.DashPathEffect.Make([14, 12], -phase % 26))
    path = skia.Path(); path.moveTo(x0, y0); path.lineTo(x1, y1); c.drawPath(path, p)

def dial(c, x, y, r, t, a, lab=None, rgb=PAPER, spin=0.6):
    circle(c, x, y, r, rgb, a=a, w=1.6)
    ang = -math.pi / 2 + math.sin(t * spin + x * 0.01) * 1.2
    line(c, x, y, x + r * 0.8 * math.cos(ang), y + r * 0.8 * math.sin(ang), rgb, 2, a)
    if lab: text(c, lab, x, y + r + 24, 'mono', 15, STONE, alpha=a, align='center', tracking=1)

def interferometer(c, t, a, stretch=0.0, flicker=0.0, knobs=0.0):
    lt = t
    ex = (L_EX[0] + 36 * stretch, L_EX[1]); ey = (L_EY[0], L_EY[1] + 36 * stretch)
    # laser
    rect(c, L_LASER[0] - 60, L_LASER[1] - 22, 70, 44, PAPER, a=a, sw=1.8)
    text(c, 'LASER', L_LASER[0] - 25, L_LASER[1] + 52, 'mono', 15, STONE, alpha=a, align='center', tracking=1)
    # beam splitter (diagonal)
    line(c, L_BS[0] - 26, L_BS[1] + 26, L_BS[0] + 26, L_BS[1] - 26, PAPER, 3, a)
    text(c, 'BEAM SPLITTER', L_BS[0] + 40, L_BS[1] + 46, 'mono', 15, STONE, alpha=a, tracking=1)
    # mirrors
    line(c, ex[0], ex[1] - 34, ex[0], ex[1] + 34, PAPER, 5, a)
    line(c, ey[0] - 34, ey[1], ey[0] + 34, ey[1], PAPER, 5, a)
    text(c, 'MIRROR', ex[0], ex[1] - 50, 'mono', 15, STONE, alpha=a, align='center', tracking=1)
    text(c, 'MIRROR', ey[0] + 50, ey[1] + 5, 'mono', 15, STONE, alpha=a, tracking=1)
    # detector
    circle(c, L_DET[0], L_DET[1], 22, PAPER, a=a, w=1.8)
    if flicker > 0:
        circle(c, L_DET[0], L_DET[1], 20, PAPER, a=a * flicker)
        circle(c, L_DET[0], L_DET[1], 34 + 12 * flicker, PAPER, a=a * flicker * 0.3, w=2)
    text(c, 'DETECTOR', L_DET[0] + 40, L_DET[1] + 6, 'mono', 15, STONE, alpha=a, tracking=1)
    return ex, ey

def ch2(c, t):
    if in_recap(t): recap_card(c, t); return
    if in_title(t): title_card(c, t); return
    tb = S('b1')
    if t < S('b5') - 0.05:
        a = win(t, tb - 0.3, S('b5') - 0.45)
        st = 0.0; fl = 0.0
        if t >= S('b3'):
            st = math.sin((t - S('b3')) * 2 * math.pi * 0.6) * out_cubic(ph(t, S('b3') + 0.4, 0.6))
            fl = abs(st)
        ex, ey = interferometer(c, t, a, st, fl)
        ph_ = (t - tb) * 160
        k1 = out_cubic(ph(t, tb + 0.6, 0.6)); k2 = out_cubic(ph(t, tb + 1.2, 0.9))
        beam(c, L_LASER, L_BS, a, k1, ph_)
        beam(c, L_BS, ex, a, k2, ph_); beam(c, L_BS, ey, a, k2, ph_)
        if t >= S('b2'):
            k3 = out_cubic(ph(t, S('b2') + 0.5, 0.8))
            beam(c, L_BS, (L_DET[0], L_DET[1] - 22), a * 0.7, k3, ph_, w=1.6)
            if t < S('b3'):
                label(c, 'DARK · THE BEAMS CANCEL', L_DET[0] - 40, L_DET[1] + 70, t, S('b2') + 1.2, S('b3'), size=LS, rgb=PAPER, align='center')
        if t >= S('b3') and t < S('b4'):
            label(c, 'FLICKER = THE SIGNAL', L_DET[0] - 40, L_DET[1] + 70, t, S('b3') + 1.4, S('b4'), size=LS, rgb=PAPER, align='center')
        if t >= S('b4'):
            ka = out_cubic(ph(t, S('b4') + 0.3, 0.5)) * a
            dial(c, L_LASER[0] - 25, L_LASER[1] - 80, 18, t, ka, 'POWER')
            dial(c, L_BS[0] - 70, L_BS[1] - 70, 18, t, out_cubic(ph(t, S('b4') + 0.8, 0.5)) * a, 'REFLECTIVITY')
            dial(c, ex[0] - 60, ex[1] + 80, 18, t, out_cubic(ph(t, S('b4') + 1.3, 0.5)) * a, 'TUNING')
            dial(c, ey[0] - 90, ey[1] + 70, 18, t, out_cubic(ph(t, S('b4') + 1.8, 0.5)) * a, 'REFLECTIVITY')
            dial(c, 1440, 520, 18, t, out_cubic(ph(t, S('b4') + 2.3, 0.5)) * a, 'LENGTH')
        if t < S('b2') - 0.05:
            cue_head(c, t, 'b1', ['Measure it', 'with light.'])
            term(c, t, 'interferometer', 'two beams of light that cancel, unless an arm changes length', S('b1') + 1.0, S('b2') - 0.3)
        elif t < S('b3') - 0.05: cue_head(c, t, 'b2', ['Beams meet', 'and cancel.'])
        elif t < S('b4') - 0.05: cue_head(c, t, 'b3', ['A wave breaks', 'the balance.'])
        else:
            cue_head(c, t, 'b4', ['Every setting', 'is a knob.'])
            term(c, t, 'knob', 'one adjustable number: a reflectivity, a tuning, a power, a length', S('b4') + 2.6, S('b5') - 0.3)
        takeaway(c, t)          # v2: chapter 3 ends on this scene
        badge(c, 'STD' if t < S('b4') else 'RULE', a)
        return
    if t < S('b6') - 0.05:
        a = win(t, S('b5') - 0.3, S('b6') - 0.4)
        gx0, gy0, cell = 1080, 230, 120
        rng = np.random.default_rng(3)
        icons = ['M', 'B', 'M', 'L', 'M', 'B', 'M', 'M', 'B']
        for i in range(3):
            for j in range(3):
                x, y = gx0 + j * cell, gy0 + i * cell
                kk = out_quart(ph(t, S('b5') + 0.1 + (i * 3 + j) * 0.05, 0.35))
                if kk: rect(c, x, y, cell - 10, cell - 10, PAPER, a=a * kk, sw=1.6)
        for j in range(3):
            for (x, y) in ((gx0 + j * cell, gy0 - cell), (gx0 + j * cell, gy0 + 3 * cell), (gx0 - cell, gy0 + j * cell), (gx0 + 3 * cell, gy0 + j * cell)):
                kk = out_quart(ph(t, S('b5') + 0.6, 0.35))
                if kk: rect(c, x, y, cell - 10, cell - 10, STONE, a=a * kk * 0.8, sw=1.2)
        n = int(count(t, S('b5') + 0.6, 2.2, 200))
        pts = rng.uniform([gx0 - cell + 10, gy0 - cell + 10], [gx0 + 4 * cell - 20, gy0 + 4 * cell - 20], (200, 2))
        for i in range(n):
            x, y = pts[i]; line(c, x, y - 5, x, y + 5, PAPER, 1.4, a * 0.8)
        label(c, 'HIDDEN LAYOUT · 3 × 3 GRID', gx0 + 1.5 * cell - 5, gy0 + 4 * cell + 30, t, S('b5') + 0.4, None, size=LS, align='center')
        bignum(c, f'~{n}', MX, 600, t, S('b5') + 0.5, S('b6') - 0.4, size=130)
        sub(c, 'knobs', MX + 20 + text_width(f'~{n}', 'monol', 130), 600, t, S('b5') + 0.8, S('b6') - 0.4, size=34, rgb=STONE)
        cue_head(c, t, 'b5', ['The challenge:', 'a hidden layout.'])
        term(c, t, 'layout', 'which parts sit where on the grid. Fixed, and hidden from us.', S('b5') + 1.6, S('b6') - 0.4, y=720)
        badge(c, 'RULE', a)
        return
    if t < S('t2') - 0.05:
        a = win(t, S('b6') - 0.3, S('t2') - 0.4)
        for i in range(10):
            r, q = divmod(i, 5)
            x = 900 + q * 172; y = 260 + r * 230
            kk = out_quart(ph(t, S('b6') + i * 0.06, 0.35))
            if not kk: continue
            rect(c, x, y, 150, 190, PAPER, a=a * kk, sw=1.4)
            cxx, cyy = x + 75, y + 100
            path = skia.Path(); path.addArc(skia.Rect.MakeLTRB(cxx - 38, cyy - 38, cxx + 38, cyy + 38), -90, 360 * kk)
            c.drawPath(path, stroke(PAPER, 2.2, a * kk))
            text(c, '4 h', cxx, cyy + 7, 'mono', 18, PAPER, alpha=a * kk, align='center', tracking=1)
            text(c, f'LAYOUT {i + 1}', x + 12, y + 28, 'mono', 14, STONE, alpha=a * kk, tracking=1)
        cue_head(c, t, 'b6', ['We submit', 'the search.'], size=72)
        sub(c, 'score = mean over 10 unseen layouts', MX, 520, t, S('b6') + 1.0, S('t2') - 0.4, size=28)
        badge(c, 'RULE', a)
        return
    # t2: a design is a list of numbers (real case-6 values)
    a = win(t, S('t2') - 0.3, None)
    vals = D.C6_X[:14]
    for i, v in enumerate(vals):
        kk = out_cubic(ph(t, S('t2') + i * 0.05, 0.4))
        y = 150 + i * 38
        text(c, f'knob {i + 1:>3}', 1050, y + (1 - kk) * 10, 'mono', 19, STONE, alpha=a * kk, tracking=1)
        text(c, f'{v:+.6g}', 1260, y + (1 - kk) * 10, 'mono', 19, PAPER, alpha=a * kk, tracking=1)
        text(c, D.C6_NAMES[i], 1470, y + (1 - kk) * 10, 'mono', 15, STONE, alpha=a * kk * 0.8, tracking=1)
    text(c, f'…  {D.N_PARAMS} numbers in total  (case-6 design, measured)', 1050, 150 + 14 * 38 + 6, 'mono', 17, STONE,
         alpha=a * out_cubic(ph(t, S('t2') + 0.8, 0.4)), tracking=1)
    ka = takeaway(c, t)
    badge(c, 'MEAS', a * (1 - ka))

# ======================================================================== CH 3 / 4 shared chart
CX0, CY0, CX1, CY1 = 860, 200, 1760, 640
def fx(f): return lerp(CX0, CX1, (math.log10(f) - math.log10(20)) / (math.log10(5000) - math.log10(20)))
UU = np.linspace(0, 1, 50)
FX = np.array([fx(f) for f in D.FREQ])
def voy(u): return 0.95 * (np.asarray(u) - 0.52) ** 2 * 2.2 + 0.85 * np.exp(-np.asarray(u) * 6) + 0.55
def ours_sch(u, k):    # SCHEMATIC candidate: starts above Voyager everywhere, then dips mid-band
    u = np.asarray(u)
    return voy(u) + 0.38 - k * (0.62 * np.exp(-((u - 0.62) / 0.2) ** 2))
def Ya(v): return lerp(CY1 - 20, CY0 + 20, (np.asarray(v) - 0.3) / 2.1)

def axes(c, t, a, ylab='NOISE  (lower = quieter)'):
    line(c, CX0, CY1, CX1, CY1, STONE, 1.2, a); line(c, CX0, CY0, CX0, CY1, STONE, 1.2, a)
    for f, lab in ((20, '20 Hz'), (100, '100'), (1000, '1 kHz'), (5000, '5 kHz')):
        x = fx(f); line(c, x, CY1, x, CY1 + 8, STONE, 1, a)
        text(c, lab, x, CY1 + 30, 'mono', 15, STONE, alpha=a, align='center', tracking=1)
    text(c, 'LOW RUMBLE', CX0, CY1 + 62, 'mono', 14, STONE, alpha=a * 0.8, tracking=1)
    text(c, 'HIGH HISS', CX1, CY1 + 62, 'mono', 14, STONE, alpha=a * 0.8, tracking=1, align='right')
    text(c, 'FREQUENCY (PITCH)', (CX0 + CX1) / 2, CY1 + 62, 'mono', 14, STONE, alpha=a, tracking=1, align='center')
    c.save(); c.rotate(-90, CX0 - 22, (CY0 + CY1) / 2)
    text(c, ylab, CX0 - 22, (CY0 + CY1) / 2, 'mono', 14, STONE, alpha=a, tracking=1, align='center')
    c.restore()

def ch3(c, t):
    if in_recap(t): recap_card(c, t); return
    if in_title(t): title_card(c, t); return
    a = win(t, S('c1') - 0.3, None)
    xs = np.linspace(CX0, CX1, 400)
    rng = np.random.default_rng(11)
    jit = np.convolve(rng.normal(size=460), np.ones(6) / 6, 'same')[:400]
    if t < S('c2') + 1.6:
        # c1: noise hides a wave; then morph into a curve
        lt = t - S('c1')
        m = out_cubic(ph(t, S('c2') + 0.2, 1.4))   # morph to curve
        sig = 22 * np.sin(np.linspace(0, 18 * np.pi, 400) + lt * 3) * (1 - m)
        jy = (CY0 + CY1) / 2 + jit * 95 * (1 - m) + sig
        cy_ = Ya(ours_sch(np.linspace(0, 1, 400), 0.0))
        ys = jy * (1 - m) + cy_ * m
        poly(c, np.c_[xs, ys], PAPER, 1.6, a)
        if m < 0.5:
            poly(c, np.c_[xs, (CY0 + CY1) / 2 + 22 * np.sin(np.linspace(0, 18 * np.pi, 400) + lt * 3)], SIGNAL if False else STONE, 1.2, a * 0.6 * (1 - 2 * m), dash=(4, 6))
            label(c, 'A REAL WAVE (DASHED) · HIDDEN IN NOISE', CX0, CY0 - 10, t, S('c1') + 0.8, S('c2') + 0.3, size=LS - 1)
    else:
        k = out_cubic(ph(t, S('c4') + 0.4, 1.6)) if t >= S('c4') else 0.0
        oy = Ya(ours_sch(np.linspace(0, 1, 400), k))
        vy = Ya(voy(np.linspace(0, 1, 400)))
        if t >= S('c3'):
            poly(c, np.c_[xs, vy], STONE, 1.8, a, dash=(9, 8), upto=out_cubic(ph(t, S('c3') + 0.3, 1.2)))
            label(c, 'VOYAGER · REFERENCE', CX1 - 10, vy[-1] + 46, t, S('c3') + 1.0, None, size=LS, rgb=STONE, align='right')
        poly(c, np.c_[xs, oy], PAPER, 2.4, a)
        if k > 0:
            below = oy > vy + 0.5   # screen y larger = lower curve
            idx = np.where(below)[0]
            if len(idx) > 2:
                pth = path_of(np.r_[np.c_[xs[idx], oy[idx]], np.c_[xs[idx][::-1], vy[idx][::-1]]], close=True)
                c.drawPath(pth, fill(SIGNAL, 0.22 * a * k))
                poly(c, np.c_[xs[idx], oy[idx]], SIGNAL, 2.8, a * k)
                label(c, 'QUIETER THAN VOYAGER', xs[idx].mean(), oy[idx].max() + 28, t, S('c4') + 1.4, None, size=LS, rgb=SIGNAL, align='center')
        label(c, 'OUR DESIGN', CX0 + 12, oy[0] - 18, t, S('c2') + 1.6, None, size=LS, rgb=PAPER)
    if t >= S('c2') + 0.2: axes(c, t, a * out_cubic(ph(t, S('c2') + 0.2, 0.8)))
    if t < S('c2') - 0.05:
        cue_head(c, t, 'c1', ['Noise can hide', 'a real wave.'])
        term(c, t, 'noise', 'random jitter in the detector that has nothing to do with a wave', S('c1') + 1.2, S('c2') - 0.3)
    elif t < S('c3') - 0.05:
        cue_head(c, t, 'c2', ['Noise differs', 'at every pitch.'])
        term(c, t, 'frequency', 'the pitch of a wave, in hertz: how many times per second it flips', S('c2') + 1.4, S('c3') - 0.3)
    elif t < S('c4') - 0.05:
        cue_head(c, t, 'c3', ['Compare with', 'Voyager.'])
        term(c, t, 'Voyager', 'a strong reference design by human experts: the yardstick', S('c3') + 1.2, S('c4') - 0.3)
    else:
        cue_head(c, t, 'c4', ['Lower curve', '= quieter.'], hold_to=S('t3'))
    ka = takeaway(c, t)
    badge(c, 'SCH', a * (1 - ka))

def Yr(v): return lerp(CY1 - 30, CY0 + 30, (np.asarray(v) + 1.0) / 2.2)

def ch4(c, t):
    if in_recap(t): recap_card(c, t); return
    if in_title(t): title_card(c, t); return
    a = win(t, S('d1') - 0.3, None)
    m = out_cubic(ph(t, S('d2') + 0.2, 1.6)) if t >= S('d2') else 0.0   # morph absolute -> ratio
    vs = voy(UU); os_ = ours_sch(UU, 0.35)
    # absolute positions -> ratio positions
    ya_o = Ya(os_); ya_v = Ya(vs)
    yr_o = Yr(D.ONE_RUN); yr_v = Yr(np.zeros(50))
    yo = ya_o * (1 - m) + yr_o * m; yv = ya_v * (1 - m) + yr_v * m
    axes(c, t, a, ylab='NOISE  (lower = quieter)' if m < 0.5 else 'log10( OURS ÷ VOYAGER )')
    poly(c, np.c_[FX, yv], STONE, 1.8, a, dash=(9, 8))
    poly(c, np.c_[FX, yo], PAPER, 2.2, a * (1 - 0.5 * out_cubic(ph(t, S('d4') + 0.3, 0.8))))
    n = int(count(t, S('d1') + 0.2, 1.6, 50))
    for i in range(n):
        line(c, FX[i], yv[i], FX[i], yo[i], STONE if yo[i] < yv[i] else SIGNAL, 1.2, a * 0.7)
        circle(c, FX[i], yo[i], 3.6, PAPER if (m < 0.5 or D.ONE_RUN[i] >= 0) else SIGNAL, a=a)
    if t < S('d2') - 0.05:
        cue_head(c, t, 'd1', ['Fifty', 'checkpoints.'])
        bignum(c, str(n), MX, 600, t, S('d1') + 0.1, S('d2') - 0.3, size=130)
        sub(c, 'frequencies, 20 Hz – 5 kHz,', MX, 660, t, S('d1') + 0.6, S('d2') - 0.3, size=24)
        sub(c, 'evenly spaced on a log scale', MX, 694, t, S('d1') + 0.7, S('d2') - 0.3, size=24)
        badge(c, 'RULE', a); return
    if m > 0.3:
        label(c, '0  =  AS QUIET AS VOYAGER', CX0 + 12, yv[0] + 26, t, S('d2') + 1.4, None, size=LS, rgb=STONE)
        for v, lab in ((1, '+1 = 10× noisier'), (-1, '−1 = 10× quieter')):
            yy = Yr(v); line(c, CX0 - 6, yy, CX0, yy, STONE, 1, a * m)
            text(c, lab, CX0 + 12, yy - 8, 'mono', 14, STONE, alpha=a * m, tracking=1)
    if t < S('d3') - 0.05:
        cue_head(c, t, 'd2', ['Divide by Voyager,', 'take the log.'])
        term(c, t, 'log10', 'counts factors of ten: +1 is ten times noisier, −1 ten times quieter', S('d2') + 2.2, S('d3') - 0.3)
        badge(c, 'MEAS', a); return
    if t < S('d4') - 0.05:
        cue_head(c, t, 'd3', ['Zero means', 'Voyager.'])
        sub(c, 'below zero = quieter than Voyager', MX, 520, t, S('d3') + 0.6, S('d4') - 0.3, size=28, rgb=SIGNAL)
        badge(c, 'MEAS', a); return
    mval = float(D.ONE_RUN.mean())
    k = out_cubic(ph(t, S('d4') + 0.5, 0.9))
    line(c, CX0, Yr(mval), CX0 + (CX1 - CX0) * k, Yr(mval), PAPER, 3, a)
    label(c, f'AVERAGE  {fmt_signed(mval)}', CX1 - 10, Yr(mval) - 16, t, S('d4') + 1.0, None, size=LS, rgb=PAPER, align='right')
    if t < S('d5') - 0.05:
        cue_head(c, t, 'd4', ['Average it.', 'That is the loss.'])
        sub(c, 'loss = average of 50  +  power penalty', MX, 520, t, S('d4') + 1.0, S('d5') - 0.3, size=28, rgb=PAPER, family='mono')
        term(c, t, 'loss', 'the one score of a design. Lower is better.', S('d4') + 2.2, S('d5') - 0.3)
        badge(c, 'RULE', a); return
    v = count(t, S('d5'), 1.2, D.ONE_RUN_LOSS)
    bignum(c, fmt_signed(v), MX, 470, t, S('d5'), None, size=150)
    sub(c, f'≈ {10 ** D.ONE_RUN_LOSS:.1f}× noisier than Voyager', MX, 540, t, S('d5') + 0.6, None, size=30)
    label(c, f'RUN {D.ONE_RUN_ID} · CASE 1 · MEASURED', MX, 600, t, S('d5') + 0.8, None, size=LS, rgb=STONE)
    ka = takeaway(c, t)
    badge(c, 'MEAS', a * (1 - ka))
