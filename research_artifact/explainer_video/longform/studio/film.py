"""frame(t) -> skia.Image. Pure function of time. 16:9 only."""
import math
import numpy as np
import skia
from core import *
import data as D
from narration import CHAPTERS, CUES
from base import *
from terrain import *

# cue order (timeline has no ORDER)
ORDER = [c[0] for c in CUES]
RNG = np.random.default_rng(7)

# ---------- shared camera for the map chapters ----------
def map_cam(t, t0, cx=640, cy=640):
    k = inout_sine(ph(t, t0, 70))
    return Cam(lerp(-0.16, -0.04, k), lerp(0.86, 0.96, k), 3.6, cx, cy, 1080, zs=0.34)

# ---------- chapter motifs ----------
def motif_01(c, lt, dur, ko, box):
    x0, y0, x1, y1 = box
    # L-shape arms
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 20
    a = 1 - ko
    poly(c, [(cx - 90, cy - 80), (cx - 90, cy + 70), (cx + 100, cy + 70)], PAPER, 2.4, a, upto=out_cubic(ph(lt, 0.3, 0.8)))

def motif_02(c, lt, dur, ko, box):
    x0, y0, x1, y1 = box
    xs = np.linspace(x0 + 20, x1 - 40, 40)
    ys = y0 + 70 + 40 * np.sin(np.linspace(0, 4 * np.pi, 40)) * np.linspace(1, 0.2, 40)
    poly(c, np.c_[xs, ys], PAPER, 1.8, 1 - ko, upto=out_cubic(ph(lt, 0.2, 0.9)))
    k = out_cubic(ph(lt, 0.9, 0.6))
    circle(c, xs[-1], ys[-1], 5 + 4 * (1 - k), PAPER, a=(1 - ko) * k)

def motif_03(c, lt, dur, ko, box):
    x0, y0, x1, y1 = box
    n = 7; dx = (x1 - x0 - 40) / (n - 1); dy = (y1 - y0 - 30) / (n - 1)
    for i in range(n):
        for j in range(n):
            kk = out_quart(ph(lt, 0.15 + (i * n + j) * 0.012, 0.25))
            if kk > 0: circle(c, x0 + 20 + j * dx, y0 + 20 + i * dy, 3, PAPER, a=(1 - ko) * kk)

def motif_04(c, lt, dur, ko, box):
    x0, y0, x1, y1 = box
    ticks = np.logspace(-9, 13, 9)
    xs = np.linspace(x0 + 30, x1 - 30, 9)
    line(c, x0 + 30, (y0 + y1) / 2, x1 - 30, (y0 + y1) / 2, STONE, 1.5, 1 - ko, upto=out_cubic(ph(lt, 0.2, 0.7)))
    for i, (x, t) in enumerate(zip(xs, ticks)):
        k = out_quart(ph(lt, 0.3 + i * 0.05, 0.2))
        line(c, x, (y0 + y1) / 2 - 18, x, (y0 + y1) / 2 + 18, PAPER, 1.4, (1 - ko) * k)
        if i in (0, 4, 8):
            lab = f'10^{int(round(math.log10(t)))}'
            text(c, lab, x, (y0 + y1) / 2 + 40, 'mono', 14, STONE, alpha=(1 - ko) * k, align='center', tracking=1)

def motif_05(c, lt, dur, ko, box):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for i, ang in enumerate(np.linspace(-0.9, 0.9, 7)):
        k = out_cubic(ph(lt, 0.2 + i * 0.05, 0.5))
        x2 = cx + 160 * math.sin(ang); y2 = cy - 80 * math.cos(ang)
        line(c, cx, cy, lerp(cx, x2, k), lerp(cy, y2, k), PAPER if i != 3 else PAPER, 1.6, 1 - ko)

def motif_06(c, lt, dur, ko, box):
    x0, y0, x1, y1 = box
    xs = np.linspace(x0 + 20, x1 - 20, 40)
    for yoff, col, phase in ((55, PAPER, 0.2), (110, SIGNAL, 0.5)):
        ys = y0 + yoff + 18 * np.sin(np.linspace(0, 3 * np.pi, 40) + phase)
        poly(c, np.c_[xs, ys], col, 1.8, 1 - ko, upto=out_cubic(ph(lt, phase, 0.8)))

def motif_07(c, lt, dur, ko, box):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 10
    R = 70
    k = out_cubic(ph(lt, 0.25, 0.9))
    path = skia.Path(); path.addArc(skia.Rect.MakeLTRB(cx - R, cy - R, cx + R, cy + R), -90, 360 * 0.7 * k)
    c.drawPath(path, stroke(PAPER, 2.4, 1 - ko))
    text(c, '15 min', cx, cy + 8, 'mono', 18, STONE, alpha=(1 - ko) * k, align='center', tracking=1)

MOTIFS = {1: motif_01, 2: motif_02, 3: motif_03, 4: motif_04, 5: motif_05, 6: motif_06, 7: motif_07}

# ---------- chapter 1 ----------
def ch1(c, t):
    # open title
    if t < S('a1'):
        k = out_expo(ph(t, 0.3, 0.9)); ko = inout_cubic(ph(t, S('a1') - 0.4, 0.4))
        text(c, 'LEARN2DESIGN', W / 2, 470 + (1 - k) * 40, 'serif', 92, PAPER, alpha=k * (1 - ko), align='center')
        text(c, 'HOW THE SEARCH WORKS', W / 2, 560, 'mono', 24, STONE, alpha=k * (1 - ko), align='center', tracking=4)
        return
    if in_card(t): return
    # a1: UIFO grid + dials
    if t < E('a1') + 0.4:
        a = fade_win(t, S('a1'), E('a1') + 0.35)
        # 3x3 interior + boundary ring
        gx0, gy0, cell = 980, 280, 90
        for i in range(3):
            for j in range(3):
                x, y = gx0 + j * cell, gy0 + i * cell
                kk = out_quart(ph(t, S('a1') + 0.2 + (i * 3 + j) * 0.04, 0.3))
                rect(c, x, y, cell - 8, cell - 8, PAPER, a=0, sw=1.6 if kk else None)
                if kk: rect(c, x, y, cell - 8, cell - 8, PAPER, a=a * kk, sw=1.6)
        # boundary
        for j in range(3):
            for (x, y, lab) in ((gx0 + j * cell, gy0 - cell, 'L'), (gx0 + j * cell, gy0 + 3 * cell, 'S'),
                                (gx0 - cell, gy0 + j * cell, 'D' if j == 1 else 'L'), (gx0 + 3 * cell, gy0 + j * cell, 'S')):
                kk = out_quart(ph(t, S('a1') + 0.6, 0.35))
                if kk: rect(c, x, y, cell - 8, cell - 8, STONE, a=a * kk, sw=1.4)
        n = int(count(t, S('a1') + 0.8, 1.2, 200))
        bignum(c, f'~{n}', MX, 520, t, S('a1') + 0.6, E('a1') + 0.2, size=160)
        sub(c, 'continuous parameters', MX, 580, t, S('a1') + 1.0, E('a1') + 0.2, size=BS)
        label(c, 'UIFO · 3×3 GRID  ·  TOPOLOGY FIXED', MX, 640, t, S('a1') + 1.2, E('a1') + 0.2, size=LS, rgb=STONE)
        return
    # a2: curve sinking below Voyager
    if t < E('a2') + 0.3:
        a = fade_win(t, S('a2') - 0.1, E('a2') + 0.3)
        rect_box = (900, 280, 1700, 820)
        x0, y0, x1, y1 = rect_box
        # axes
        line(c, x0, y1, x1, y1, STONE, 1.2, a); line(c, x0, y0, x0, y1, STONE, 1.2, a)
        # Voyager dashed
        yv = (y0 + y1) / 2
        poly(c, [(x0, yv), (x1, yv)], STONE, 1.4, a, dash=(8, 8))
        label(c, 'VOYAGER', x1 - 10, yv - 14, t, S('a2'), E('a2'), size=LS, rgb=STONE, align='right')
        k = out_cubic(ph(t, S('a2') + 0.4, 1.6))
        xs = np.linspace(x0, x1, 80)
        ys = yv - 30 * (1 - k) + (60 * np.sin(np.linspace(0.4, 3.4, 80)) ** 2 + 40) * k
        poly(c, np.c_[xs, ys], SIGNAL if k > 0.4 else PAPER, 2.2, a, upto=out_cubic(ph(t, S('a2') + 0.3, 1.4)))
        headline_at(c, ['Quieter than', 'the best human', 'design.'], MX, 380, t, S('a2'), E('a2') + 0.1, size=64)
        return
    # a3: 10 tiles + clock
    if t < E('a3') + 0.3:
        a = fade_win(t, S('a3') - 0.1, E('a3') + 0.3)
        for i in range(10):
            r, q = divmod(i, 5)
            x = 900 + q * 170; y = 340 + r * 220
            kk = out_quart(ph(t, S('a3') + i * 0.06, 0.3))
            rect(c, x, y, 150, 180, PAPER, a=0, sw=1.4)
            if kk:
                rect(c, x, y, 150, 180, PAPER, a=a * kk, sw=1.4)
                # clock arc
                cx, cy = x + 75, y + 85
                path = skia.Path(); path.addArc(skia.Rect.MakeLTRB(cx - 36, cy - 36, cx + 36, cy + 36), -90, 360 * kk)
                c.drawPath(path, stroke(PAPER, 2.2, a * kk))
                text(c, '4 h', cx, cy + 6, 'mono', 16, PAPER, alpha=a * kk, align='center', tracking=1)
                text(c, f'T{i + 1}', x + 14, y + 28, 'mono', 16, STONE, alpha=a * kk, tracking=1)
        headline_at(c, ['Ten layouts.', 'Four hours each.'], MX, 400, t, S('a3'), E('a3') + 0.1, size=64)
        sub(c, 'score  =  mean of 10   ·   lower is better', MX, 560, t, S('a3') + 0.8, E('a3') + 0.1, size=BS)
        return
    # a4
    a = fade_win(t, S('a4') - 0.1, E('a4') + 0.4)
    headline_at(c, ['We submit', 'the search.'], MX, 460, t, S('a4'), E('a4') + 0.3, size=110)

# ---------- chapter 2 ----------
def chart_box(): return (860, 260, 1740, 820)

def ch2(c, t):
    if in_card(t): return
    x0, y0, x1, y1 = chart_box()
    # shared chart frame from b1 onward
    if t >= S('b1') and t < E('b7') + 0.5:
        a_frame = 1.0
        line(c, x0, y1, x1, y1, STONE, 1.2, a_frame); line(c, x0, y0, x0, y1, STONE, 1.2, a_frame)
        for f, lab in ((20, '20 Hz'), (200, '200'), (2000, '2 kHz'), (5000, '5 kHz')):
            u = (math.log10(f) - math.log10(20)) / (math.log10(5000) - math.log10(20))
            x = lerp(x0, x1, u)
            line(c, x, y1, x, y1 + 8, STONE, 1, a_frame)
            text(c, lab, x, y1 + 28, 'mono', 14, STONE, alpha=a_frame, align='center', tracking=1)
    # b1 absolute curves (SCHEMATIC)
    if t < E('b1') + 0.2:
        a = fade_win(t, S('b1'), E('b1') + 0.2)
        uu = np.linspace(0, 1, 80)
        # Voyager schematic
        def voy(u): return 0.55 * (u - 0.55) ** 2 + 0.4 * np.exp(-u * 5) + 0.55
        vy = np.array([voy(u) for u in uu])
        # candidate = Voyager * 10^ratio  (so later ÷ is exact); use ONE_RUN
        ratio = np.interp(uu, np.linspace(0, 1, 50), D.ONE_RUN)
        cy = vy + ratio * 0.55   # display scale
        def Y(v): return lerp(y1 - 40, y0 + 40, (v - 0.2) / 1.6)
        poly(c, np.c_[np.linspace(x0, x1, 80), Y(vy)], STONE, 1.6, a, dash=(7, 7), upto=out_cubic(ph(t, S('b1') + 0.3, 1.0)))
        poly(c, np.c_[np.linspace(x0, x1, 80), Y(cy)], PAPER, 2.2, a, upto=out_cubic(ph(t, S('b1') + 0.7, 1.1)))
        label(c, 'S_VOYAGER  (schematic)', x1 - 10, Y(vy[-1]) - 12, t, S('b1') + 0.5, E('b1'), size=LS, rgb=STONE, align='right')
        label(c, 'S(f)  CANDIDATE', x1 - 10, Y(cy[-1]) - 12, t, S('b1') + 1.0, E('b1'), size=LS, rgb=PAPER, align='right')
        headline_at(c, ['One design.', 'One curve.'], MX, 380, t, S('b1'), E('b1'), size=64)
        return
    # b2: 50 sample dots
    if t < E('b2') + 0.2:
        a = fade_win(t, S('b2') - 0.1, E('b2') + 0.2)
        uu = np.linspace(0, 1, 50)
        def voy(u): return 0.55 * (u - 0.55) ** 2 + 0.4 * np.exp(-u * 5) + 0.55
        def Y(v): return lerp(y1 - 40, y0 + 40, (v - 0.2) / 1.6)
        cy = np.array([voy(u) for u in uu]) + D.ONE_RUN * 0.55
        xs = np.linspace(x0, x1, 50)
        poly(c, np.c_[xs, Y(cy)], PAPER, 1.6, a * 0.5)
        n = int(count(t, S('b2'), 1.4, 50))
        for i in range(n):
            circle(c, xs[i], Y(cy[i]), 4, PAPER, a=a)
        bignum(c, str(n), MX, 480, t, S('b2'), E('b2'), size=140)
        sub(c, 'log-spaced pitches', MX, 540, t, S('b2') + 0.4, E('b2'), size=BS)
        return
    # b3: morph to measured ratio
    if t < E('b3') + 0.2:
        a = fade_win(t, S('b3') - 0.1, E('b3') + 0.2)
        lam = out_cubic(ph(t, S('b3'), 1.4))
        xs = np.linspace(x0, x1, 50)
        # absolute-display → ratio-display
        def voy(u): return 0.55 * (u - 0.55) ** 2 + 0.4 * np.exp(-u * 5) + 0.55
        uu = np.linspace(0, 1, 50)
        abs_y = np.array([voy(u) for u in uu]) + D.ONE_RUN * 0.55
        def Ya(v): return lerp(y1 - 40, y0 + 40, (v - 0.2) / 1.6)
        # ratio axis: −1 … +1.5
        def Yr(v): return lerp(y1 - 40, y0 + 40, (v + 1.0) / 2.5)
        ys = (1 - lam) * Ya(abs_y) + lam * Yr(D.ONE_RUN)
        zero = (1 - lam) * Ya(np.array([voy(u) for u in uu])) + lam * Yr(np.zeros(50))
        poly(c, np.c_[xs, zero], STONE, 1.2, a, dash=(6, 6))
        poly(c, np.c_[xs, ys], PAPER, 2.2, a)
        for i in range(50):
            if abs(D.ONE_RUN[i]) > 0.01 and lam > 0.5:
                line(c, xs[i], Yr(0), xs[i], Yr(D.ONE_RUN[i]), STONE if D.ONE_RUN[i] > 0 else SIGNAL, 1.4, a * (lam - 0.5) * 2)
        headline_at(c, ['÷ Voyager,', 'then log10.'], MX, 400, t, S('b3'), E('b3'), size=64)
        return
    # b4 zero = Voyager
    if t < E('b4') + 0.2:
        a = fade_win(t, S('b4') - 0.1, E('b4') + 0.2)
        xs = np.linspace(x0, x1, 50)
        def Yr(v): return lerp(y1 - 40, y0 + 40, (v + 1.0) / 2.5)
        poly(c, np.c_[xs, Yr(np.zeros(50))], STONE, 1.6, a, dash=(6, 6))
        label(c, '0  =  VOYAGER', x0 + 14, Yr(0) - 16, t, S('b4'), E('b4'), size=LS, rgb=STONE)
        poly(c, np.c_[xs, Yr(D.ONE_RUN)], PAPER, 2.2, a)
        # tint below zero
        below = D.ONE_RUN < 0
        if below.any():
            idx = np.where(below)[0]
            for r in np.split(idx, np.where(np.diff(idx) > 1)[0] + 1):
                if len(r) < 2: continue
                poly(c, np.c_[xs[r], Yr(D.ONE_RUN[r])], SIGNAL, 2.4, a)
        headline_at(c, ['Zero means', 'Voyager.'], MX, 400, t, S('b4'), E('b4'), size=64)
        return
    # b5 formula + mean collapse
    if t < E('b5') + 0.2:
        a = fade_win(t, S('b5') - 0.1, E('b5') + 0.2)
        xs = np.linspace(x0, x1, 50)
        def Yr(v): return lerp(y1 - 40, y0 + 40, (v + 1.0) / 2.5)
        poly(c, np.c_[xs, Yr(np.zeros(50))], STONE, 1.2, a * 0.6, dash=(6, 6))
        poly(c, np.c_[xs, Yr(D.ONE_RUN)], PAPER, 1.6, a * 0.5)
        # mean line
        m = float(D.ONE_RUN.mean())
        k = out_cubic(ph(t, S('b5') + 0.4, 0.8))
        line(c, x0, Yr(m), x0 + (x1 - x0) * k, Yr(m), PAPER, 2.6, a)
        label(c, f'MEAN  {fmt_signed(m)}', x1 - 10, Yr(m) - 14, t, S('b5') + 0.8, E('b5'), size=LS, rgb=PAPER, align='right')
        headline_at(c, ['loss  =  mean', '+ power penalty'], MX, 380, t, S('b5'), E('b5'), size=56)
        return
    # b6 count
    if t < E('b6') + 0.2:
        a = fade_win(t, S('b6') - 0.1, E('b6') + 0.2)
        v = count(t, S('b6'), 1.2, D.ONE_RUN_LOSS)
        bignum(c, fmt_signed(v), MX, 480, t, S('b6'), E('b6'), size=150, rgb=PAPER)
        sub(c, f'≈ {10 ** D.ONE_RUN_LOSS:.1f}× noisier than Voyager', MX, 560, t, S('b6') + 0.6, E('b6'), size=BS)
        label(c, f'{D.ONE_RUN_ID}  ·  CASE 1  ·  MEASURED', MX, 620, t, S('b6') + 0.8, E('b6'), size=LS, rgb=STONE)
        # keep thin curve
        xs = np.linspace(x0, x1, 50)
        def Yr(v): return lerp(y1 - 40, y0 + 40, (v + 1.0) / 2.5)
        poly(c, np.c_[xs, Yr(D.ONE_RUN)], PAPER, 1.4, a * 0.4)
        return
    # b7
    a = fade_win(t, S('b7') - 0.1, E('b7') + 0.4)
    # three boxes
    for i, (lab, x) in enumerate([('DESIGN', 400), ('SIMULATOR', 860), ('LOSS', 1320)]):
        kk = out_quart(ph(t, S('b7') + i * 0.25, 0.4))
        rect(c, x, 420, 320, 200, PAPER, a=0, sw=1.6)
        if kk:
            rect(c, x, 420, 320, 200, PAPER, a=a * kk, sw=1.6)
            text(c, lab, x + 160, 520, 'mono', 22, PAPER, alpha=a * kk, align='center', tracking=2)
        if i < 2:
            line(c, x + 320, 520, x + 320 + 80, 520, STONE, 1.4, a * kk, upto=out_cubic(ph(t, S('b7') + 0.4 + i * 0.25, 0.3)))

# ---------- chapter 3 ----------
def ch3(c, t):
    if in_card(t): return
    # c1 statement
    if t < E('c1') + 0.2:
        headline_at(c, ['No hidden map.', 'No latent space.'], MX, 440, t, S('c1'), E('c1') + 0.1, size=84)
        sub(c, 'A landscape is built from evaluations.', MX, 640, t, S('c1') + 0.8, E('c1') + 0.1, size=BS)
        return
    # c2–c3 laser-scale cut
    if t < E('c3') + 0.3:
        a = fade_win(t, S('c2') - 0.1, E('c3') + 0.3)
        # axes
        x0, y0, x1, y1 = 780, 260, 1740, 820
        line(c, x0, y1, x1, y1, STONE, 1.2, a); line(c, x0, y0, x0, y1, STONE, 1.2, a)
        # log x: 0.25 … 4
        scales = [0.25, 0.5, 0.8, 0.9, 1.0, 1.1, 1.25, 1.6, 2.0, 4.0]
        def X(s): return lerp(x0, x1, (math.log10(s) - math.log10(0.25)) / (math.log10(4) - math.log10(0.25)))
        def Y(v): return lerp(y1 - 30, y0 + 30, (v + 0.6) / 3.6)   # −0.6 … +3.0
        # wall at 1.0
        xw = X(1.0)
        line(c, xw, y0, xw, y1, PAPER, 1.6, a * out_cubic(ph(t, S('c2') + 0.6, 0.4)))
        knock(c, xw + 4, y0 + 2, 250, 64)
        label(c, 'POWER WALL  ×1.0', xw + 10, y0 + 24, t, S('c2') + 0.7, E('c3'), size=LS, rgb=PAPER)
        label(c, 'INFEASIBLE', xw + 10, y0 + 54, t, S('c2') + 0.9, E('c3'), size=LS, rgb=STONE)
        for s_ in (0.25, 0.5, 1.0, 2.0, 4.0):
            text(c, f'×{s_:g}', X(s_), y1 + 28, 'mono', 15, STONE, alpha=a, align='center', tracking=1)
        for v in (0, 1, 2, 3):
            text(c, f'{v:+d}' if v else '0', x0 - 12, Y(v) + 5, 'mono', 14, STONE, alpha=a, align='right')
        poly(c, [(x0, Y(0)), (x1, Y(0))], HAIR, 1, a, dash=(5, 6))
        if t >= S('c2') + 0.8:
            for xx in np.linspace(xw, x1, 18):
                line(c, xx, y0 + 10, xx, y1 - 10, HAIR, 1, a * 0.5)
        T0 = S('c2') + 2.2
        n_done = int(D.N_POWER_SIMS * clamp((t - T0) / max(E('c3') - T0 - 0.3, 0.5))) if t >= T0 else 0
        drawn = 0
        c.save(); c.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1))
        for di, design in enumerate(D.POWER_CUT):
            seq = design['pts']
            xs = [X(p[0]) for p in seq]; ys = [Y(p[1]) for p in seq]
            col = PAPER if design['case'] == 6 else STONE
            if t < T0:
                avail = 1 if t >= S('c2') + 0.3 else 0      # only the design itself (x1.0) before sims land
                idx = [seq.index([p for p in seq if p[0] == 1.0][0])]
            else:
                avail = min(len(seq), max(0, n_done - drawn))
                idx = list(range(avail))
            if t < T0:
                j = idx[0]
                if avail: circle(c, xs[j], ys[j], 4, col, a=a)
            else:
                if avail >= 2: poly(c, np.c_[xs[:avail], ys[:avail]], col, 1.6 if col == PAPER else 1.2, a * (1 if col == PAPER else 0.6))
                for j in range(avail):
                    cc = SIGNAL if seq[j][1] < 0 and seq[j][2] else col
                    if seq[j][2]: circle(c, xs[j], ys[j], 3.6, cc, a=a)
                    else: circle(c, xs[j], ys[j], 3.6, col, a=a * 0.7, w=1.3)
            drawn += len(seq)
        c.restore()
        if t >= T0:
            bignum(c, str(min(n_done, D.N_POWER_SIMS)), MX, 560, t, T0, E('c3') + 0.2, size=110)
            sub(c, 'simulations · each dot is one', MX, 610, t, T0 + 0.3, E('c3') + 0.2, size=BS)
        else:
            headline_at(c, ['One direction:', 'all lasers.'], MX, 400, t, S('c2'), E('c2'), size=64)
        label(c, 'X: ALL LASERS SCALED', MX, 700, t, S('c2') + 0.5, E('c3'), size=LS, rgb=STONE)
        label(c, 'Y: LOSS · 13 RETAINED DESIGNS', MX, 734, t, S('c2') + 0.6, E('c3'), size=LS, rgb=STONE)
        return
    # c4 grid fill → terrain
    if t < E('c4') + 0.3:
        a = fade_win(t, S('c4') - 0.1, E('c4') + 0.3)
        cam = Cam(-0.15, 0.85, 3.5, 1120, 600, 1250, zs=0.34)
        frac = out_cubic(ph(t, S('c4'), 3.2))
        draw_map(c, cam, fill_frac=frac, grid_n=18, alpha=a)
        headline_at(c, ['Add a second', 'direction.'], MX, 380, t, S('c4'), E('c4'), size=64)
        bignum(c, f'{int(frac * 324)}', MX, 600, t, S('c4') + 0.2, E('c4') + 0.2, size=96)
        sub(c, 'grid points of 18 × 18 · illustration', MX, 650, t, S('c4') + 0.4, E('c4') + 0.2, size=BS)
        return
    # c5 star of axes
    if t < E('c5') + 0.3:
        a = fade_win(t, S('c5') - 0.1, E('c5') + 0.3)
        cam = Cam(-0.1, 0.88, 3.5, 1120, 600, 1250, zs=0.34)
        draw_map(c, cam, rise=1, alpha=a * 0.55, show_wall=0.6, show_fence=0.6, dimk=0.3)
        # star
        cx, cy = 1120, 580
        n = 24
        for i in range(n):
            ang = 2 * math.pi * i / n - math.pi / 2
            L = 220 if i < 2 else 140
            col = PAPER if i < 2 else STONE
            k = out_cubic(ph(t, S('c5') + i * 0.02, 0.4))
            line(c, cx, cy, cx + L * math.cos(ang) * k, cy + L * math.sin(ang) * k, col, 1.6 if i < 2 else 1.1, a)
        headline_at(c, ['Two of two', 'hundred.'], MX, 400, t, S('c5'), E('c5'), size=64)
        sub(c, f'case 6 · {D.N_PARAMS} parameters', MX, 560, t, S('c5') + 0.5, E('c5'), size=BS)
        return
    # c6 cost meter
    a = fade_win(t, S('c6') - 0.1, E('c6') + 0.4)
    headline_at(c, ['4,096 sims.', 'About 6 minutes.'], MX, 400, t, S('c6'), E('c6'), size=72)
    # meter bar: full width = 4 h budget; SIGNAL = one 64x64 slice (true scale)
    x0, y0, w = MX, 640, 900
    frac = 4096 / (11 * 14400)
    k = out_cubic(ph(t, S('c6') + 0.5, 1.0))
    rect(c, x0, y0, w, 18, HAIR)
    rect(c, x0, y0, max(w * frac * k, 2), 18, PAPER)
    text(c, '4 h', x0 + w + 14, y0 + 16, 'mono', 16, STONE, tracking=1)
    label(c, f'~{frac * 100:.1f}% of a 4-hour budget at 11 sims/s', MX, y0 + 50, t, S('c6') + 0.7, E('c6'), size=LS, rgb=STONE)
    sub(c, 'One picture. Not a free look.', MX, 560, t, S('c6') + 0.8, E('c6'), size=BS)

# ---------- chapter 4 ----------
def cut_chart(c, t, a):
    """MEASURED (local SIM, case-6 reproduction): detune ONE mirror's tuning, everything else fixed."""
    if not D.CUT: return
    x0, y0, x1, y1 = 1010, 400, 1790, 800
    lo, hi = -0.6, 1.6
    def X(d): return x0 + (math.log10(d) + 5.5) / (math.log10(90) + 5.5) * (x1 - x0)
    def Y(v): return y1 - (min(max(v, lo), hi) - lo) / (hi - lo) * (y1 - y0)
    k0 = ph(t, S('d2') + 1.6, 0.5)
    if k0 <= 0: return
    label(c, 'ONE MIRROR · TUNING DETUNED', x0, y0 - 44, t, S('d2') + 1.6, E('d2'), size=LS, rgb=PAPER)
    line(c, x0, y1, x1, y1, STONE, 1.2, a * k0)
    line(c, x0, Y(0), x1, Y(0), STONE, 1.0, a * k0, dash=[6, 6])
    text(c, '0 = VOYAGER', x1, Y(0) - 10, 'mono', 15, STONE, alpha=a * k0, align='right', tracking=1)
    # optimum reference
    line(c, x0, Y(D.SIM_BASE), x1, Y(D.SIM_BASE), SIGNAL, 1.2, a * k0 * 0.8, dash=[2, 6])
    text(c, f'untouched  {fmt_signed(D.SIM_BASE)}', x0 + 6, Y(D.SIM_BASE) + 26, 'mono', 16, SIGNAL, alpha=a * k0, tracking=1)
    for d, lab in ((1e-5, '0.00001°'), (1e-3, '0.001°'), (0.1, '0.1°'), (10, '10°')):
        if d > 90: continue
        line(c, X(d), y1, X(d), y1 + 8, STONE, 1.2, a * k0)
        text(c, lab, X(d), y1 + 32, 'mono', 15, STONE, alpha=a * k0, align='center', tracking=1)
    pts = []
    for i, (d, loss, sens, feas) in enumerate(D.CUT):
        kk = out_cubic(ph(t, S('d2') + 2.0 + i * 0.25, 0.3))
        if kk <= 0: continue
        x, y = X(d), Y(loss)
        pts.append((x, y))
        if feas:
            circle(c, x, y, 7 * kk, PAPER if loss >= 0 else SIGNAL, a * kk)
        else:
            line(c, x - 7, y - 7, x + 7, y + 7, STONE, 2.0, a * kk); line(c, x - 7, y + 7, x + 7, y - 7, STONE, 2.0, a * kk)
        if loss > hi:
            text(c, f'{loss:+.1f}', x, y0 - 8, 'mono', 14, STONE, alpha=a * kk, align='center')
    if len(pts) > 1: poly(c, pts, STONE, 1.2, a * 0.6)
    if pts:
        d0, l0 = D.CUT[0][0], D.CUT[0][1]
        kk = out_cubic(ph(t, S('d2') + 2.3, 0.4))
        text(c, f'{d0:.5f}° → {fmt_signed(l0)}', pts[0][0] + 14, pts[0][1] + 34, 'mono', 18, PAPER, alpha=a * kk, tracking=1)
    nf = sum(1 for r in D.CUT if not r[3])
    if nf:
        kk = ph(t, S('d2') + 2.0 + len(D.CUT) * 0.25, 0.4)
        circle(c, x0 + 8, y1 + 70, 0, STONE, 0)
        line(c, x0 + 2, y1 + 64, x0 + 14, y1 + 76, STONE, 2.0, a * kk); line(c, x0 + 2, y1 + 76, x0 + 14, y1 + 64, STONE, 2.0, a * kk)
        text(c, 'over a power limit (infeasible)', x0 + 28, y1 + 77, 'sans', 20, STONE, alpha=a * kk)
    text(c, 'LOCAL SIM · CASE-6 REPRODUCTION', x1, y1 + 77, 'mono', 15, STONE, alpha=a * k0, align='right', tracking=1)

def ch4(c, t):
    if in_card(t): return
    # d1 families
    if t < E('d1') + 0.2:
        a = fade_win(t, S('d1'), E('d1') + 0.2)
        families = [('reflectivity', 50, '[0, 1]'), ('tuning', 50, '[−360°, 360°]'),
                    ('mass', 50, '[0.01, 200] kg'), ('length', 16, '[0.1, 4000] m'),
                    ('laser power', 4, '[0, 200] W'), ('squeeze dB', 7, '[0, 10] dB'),
                    ('squeeze angle', 7, '[−360°, 360°]')]
        y = 300
        for i, (name, n, bnd) in enumerate(families):
            kk = out_quart(ph(t, S('d1') + 0.2 + i * 0.12, 0.3))
            if kk <= 0: continue
            text(c, f'{n:3d}', MX, y, 'monol', 36, PAPER, alpha=a * kk)
            text(c, name, MX + 110, y, 'sans', 28, PAPER, alpha=a * kk)
            # fence glyph
            line(c, 900, y - 10, 900, y + 10, STONE, 1.4, a * kk)
            line(c, 900, y, 1500, y, STONE, 1.2, a * kk)
            line(c, 1500, y - 10, 1500, y + 10, STONE, 1.4, a * kk)
            text(c, bnd, 1520, y, 'mono', 18, STONE, alpha=a * kk, tracking=1)
            y += 70
        label(c, f'CASE 6 · {D.N_PARAMS} PARAMETERS', MX, 860, t, S('d1') + 0.3, E('d1'), size=LS, rgb=STONE)
        return
    # d2 cliffs (SIM)
    if t < E('d2') + 0.2:
        a = fade_win(t, S('d2') - 0.1, E('d2') + 0.2)
        headline_at(c, ['Cliffs.'], MX, 340, t, S('d2'), E('d2'), size=84)
        # two bars
        base = D.SIM_BASE
        for i, (name, loss) in enumerate([('all reflectivities × (1 + 1e-6)', D.FAM.get('rel1e-6:reflectivity', 4.52)),
                                          ('all tunings × (1 + 1e-6)', D.FAM.get('rel1e-6:tuning', 0.82))]):
            y = 480 + i * 160
            kk = out_cubic(ph(t, S('d2') + 0.4 + i * 0.5, 0.6))
            text(c, name, MX, y - 30, 'mono', 18, STONE, alpha=a * kk, tracking=1)
            # base → new
            text(c, fmt_signed(base), MX, y + 40, 'monol', 48, SIGNAL, alpha=a * kk)
            text(c, '→', MX + 280, y + 40, 'sans', 40, STONE, alpha=a * kk)
            text(c, fmt_signed(loss), MX + 340, y + 40, 'monol', 48, STONE, alpha=a * kk)
        cut_chart(c, t, a)
        return
    # d3 flats + eigen ruler
    if t < E('d3') + 0.2:
        a = fade_win(t, S('d3') - 0.1, E('d3') + 0.2)
        headline_at(c, ['Flats.'], MX, 340, t, S('d3'), E('d3'), size=84)
        rows = [('mass', D.FAM.get('rel1e-6:mass', base := D.SIM_BASE)),
                ('length', D.FAM.get('rel1e-6:length', base)),
                ('power', D.FAM.get('rel1e-6:power', base)),
                ('squeeze', D.FAM.get('rel1e-6:db', base))]
        for i, (name, loss) in enumerate(rows):
            y = 460 + i * 55
            kk = out_quart(ph(t, S('d3') + 0.3 + i * 0.1, 0.3))
            text(c, f'{name:8s}  change {loss - D.SIM_BASE:+.2e}', MX, y, 'mono', 22, PAPER, alpha=a * kk, tracking=1)
        # eigen ruler
        x0, y0 = 1000, 700
        line(c, x0, y0, x0 + 700, y0, STONE, 1.5, a)
        for i, e in enumerate([-9, -3, 0, 6, 13]):
            x = x0 + i * 175
            line(c, x, y0 - 12, x, y0 + 12, PAPER, 1.4, a)
            text(c, f'10^{e}', x, y0 + 36, 'mono', 16, STONE, alpha=a, align='center', tracking=1)
        label(c, 'HESSIAN EIGENVALUES · CASE 6', x0, y0 - 30, t, S('d3') + 0.5, E('d3'), size=LS, rgb=STONE)
        return
    # d4 ill-conditioning schematic
    if t < E('d4') + 0.2:
        a = fade_win(t, S('d4') - 0.1, E('d4') + 0.2)
        # narrow valley
        xs = np.linspace(700, 1700, 80)
        for k, off in enumerate(np.linspace(-80, 80, 9)):
            ys = 540 + off + 12 * np.sin(np.linspace(0, 4 * np.pi, 80)) * (1 - abs(off) / 100)
            poly(c, np.c_[xs, ys], PAPER if abs(off) < 20 else STONE, 1.3, a * (0.9 if abs(off) < 20 else 0.4))
        # zig-zag path
        zig = [(750, 540), (900, 500), (1050, 560), (1200, 510), (1350, 550), (1500, 520)]
        k = out_cubic(ph(t, S('d4') + 0.4, 1.2))
        n = max(2, int(len(zig) * k))
        poly(c, zig[:n], PAPER, 2.4, a)
        headline_at(c, ['No single', 'step size fits.'], MX, 400, t, S('d4'), E('d4'), size=64)
        return
    # d5 sigmoid freeze
    if t < E('d5') + 0.2:
        a = fade_win(t, S('d5') - 0.1, E('d5') + 0.2)
        # sigmoid plot
        x0, y0, x1, y1 = 900, 300, 1700, 780
        line(c, x0, y1, x1, y1, STONE, 1.2, a); line(c, x0, y0, x0, y1, STONE, 1.2, a)
        zs = np.linspace(-8, 8, 100)
        sig = 1 / (1 + np.exp(-zs))
        xs = np.linspace(x0, x1, 100); ys = y1 - sig * (y1 - y0 - 40)
        poly(c, np.c_[xs, ys], PAPER, 2.2, a, upto=out_cubic(ph(t, S('d5') + 0.3, 1.0)))
        # freeze marker at |z|~6
        k = out_quart(ph(t, S('d5') + 1.2, 0.4))
        zi = int(100 * (6 + 8) / 16)
        circle(c, xs[zi], ys[zi], 8, PAPER, a=a * k)
        label(c, 'AT THE BOUND: |z| ≈ 27.6 · step ≈ 1e-10 of range', xs[zi] - 20, ys[zi] - 30, t, S('d5') + 1.3, E('d5'), size=LS, rgb=PAPER, align='right')
        headline_at(c, ['Sigmoid', 'freezes', 'the fence.'], MX, 380, t, S('d5'), E('d5'), size=64)
        return
    # d6 power wall gauge
    if t < E('d6') + 0.2:
        a = fade_win(t, S('d6') - 0.1, E('d6') + 0.2)
        # gauge
        cx, cy, R = 1200, 560, 220
        path = skia.Path(); path.addArc(skia.Rect.MakeLTRB(cx - R, cy - R, cx + R, cy + R), 200, 140)
        c.drawPath(path, stroke(HAIR, 18, a))
        k = out_cubic(ph(t, S('d6') + 0.4, 1.2))
        path = skia.Path(); path.addArc(skia.Rect.MakeLTRB(cx - R, cy - R, cx + R, cy + R), 200, 140 * lerp(0.97, 0.998, k))
        c.drawPath(path, stroke(PAPER, 18, a))
        text(c, '3.5 MW', cx, cy + 20, 'monol', 48, PAPER, alpha=a, align='center')
        text(c, f'{lerp(97, 99.8, k):.1f}%', cx, cy - 40, 'mono', 28, PAPER, alpha=a, align='center', tracking=1)
        headline_at(c, ['The power', 'wall.'], MX, 400, t, S('d6'), E('d6'), size=72)
        return
    # d7 laser scale return
    a = fade_win(t, S('d7') - 0.1, E('d7') + 0.4)
    headline_at(c, ['×1.1 laser:', '13 of 13', 'break it.'], MX, 400, t, S('d7'), E('d7'), size=72)
    # 13 crosses
    for i in range(13):
        r, q = divmod(i, 7)
        x = 1000 + q * 100; y = 420 + r * 140
        kk = out_quart(ph(t, S('d7') + 0.3 + i * 0.05, 0.25))
        if kk:
            line(c, x - 20, y - 20, x + 20, y + 20, PAPER, 2.2, a * kk)
            line(c, x - 20, y + 20, x + 20, y - 20, PAPER, 2.2, a * kk)

# ---------- chapter 5 (centerpiece) ----------
LEDGER = [   # final loss, or measured gain / change vs N (sources C50–C66)
    ('Random search', '4.8 ± 0.03', 'e2'),
    ('Adam (organizer)', '1.1 ± 0.3', 'e3'),
    ('Our R1 entry', '0.886', 'e3'),
    ('N · ParallelAdam', '0.179  R2', 'e5'),
    ('L-BFGS-B polish', 'gain 0.001…0.005', 'e6'),
    ('HVP Newton / linewidth', 'gain 0.000…0.016', 'e6'),
    ('Power-wall slide', 'gain 0.000', 'e7'),
    ('Squeeze pinned 10 dB', 'gain ≤ 0.02', 'e7'),
    ('Unfreeze (loose)', '+0.064 vs N', 'e8'),
    ('Triangle map', '+3.7 @30 min', 'e9'),
    ('GADE (evolution)', '1.43…3.17', 'e10'),
    ('Restarts / NLS', '−0.011 vs N / none', 'e10'),
]

def ledger(c, t, a, active_upto=None):
    """Right-column measured scores. Rows light up as methods are introduced."""
    x0, y0 = 1250, 190
    knock(c, x0 - 24, y0 - 40, 690, 800, a=0.6 * a)
    text(c, 'MEASURED · LOSS (LOWER IS BETTER) · GAIN = IMPROVEMENT', x0, y0, 'mono', 17, STONE, alpha=a, tracking=1)
    line(c, x0, y0 + 16, x0 + 600, y0 + 16, HAIR, 1, a)
    for i, (name, score, cue) in enumerate(LEDGER):
        y = y0 + 60 + i * 56
        on = t >= S(cue) - 0.05
        cur = on and cue == active_upto
        col = PAPER if on else HAIR
        if cur: rect(c, x0 - 14, y - 30, 4, 40, PAPER, a=a)
        text(c, name, x0, y, 'sans', 24, col, alpha=a * (1 if on else 0.5))
        text(c, score, x0 + 620, y, 'mono', 21, col, alpha=a * (1 if on else 0.5), align='right', tracking=1)

def ch5(c, t):
    if in_card(t): return
    cam = map_cam(t, S('e1'))
    # always draw the map (dimmed early, full later)
    a = fade_win(t, S('e1') - 0.1, E('e11') + 0.5)
    show_wall = out_cubic(ph(t, S('e1') + 0.5, 0.8))
    draw_map(c, cam, rise=out_cubic(ph(t, S('e1'), 1.2)), alpha=a, show_wall=show_wall, show_fence=1.0)
    # pins for plateau / valley
    if t >= S('e1') + 1.0:
        for pp, lab, col, side in [(PL, 'N PLATEAU', PAPER, -1), (VA, 'DEEP VALLEY', SIGNAL, 1)]:
            x, y = pt(cam, *pp)
            circle(c, x, y, 5, col, a=a)
            ly = y - 70 if side < 0 else y + 50
            line(c, x, y, x, ly + 8, col, 1.2, a * 0.8)
            tw = text_width(lab, 'mono', 18, 1) + 20
            knock(c, x - tw / 2, ly - 22, tw, 34, a=0.85 * a)
            text(c, lab, x, ly, 'mono', 18, col, alpha=a, align='center', tracking=1)
    if t >= S('e1') + 1.3:
        kw = out_cubic(ph(t, S('e1') + 1.3, 0.5)) * a
        for (gx, gy, lift, lab) in ((wall_x(0.92), 0.92, 0.62, 'POWER WALL · 3.5 MW'), (0.35, 1.0, 0.50, 'PARAMETER BOUND')):
            x, y = pt(cam, gx, gy, lift)
            tw = text_width(lab, 'mono', 16, 1) + 18
            knock(c, x - tw / 2, y - 26, tw, 30, a=0.85 * kw)
            text(c, lab, x, y - 5, 'mono', 16, PAPER, alpha=kw, align='center', tracking=1)
    # ledger always
    active = None
    for cid in ['e2', 'e3', 'e5', 'e6', 'e7', 'e8', 'e9', 'e10']:
        if t >= S(cid): active = cid
    ledger(c, t, a, active_upto=active)
    TITLES = [('e1', 'One map, every method', 'SCHEMATIC SLICE · fences = bounds · curtain = 3.5 MW wall'),
              ('e2', 'Random search', 'no memory · organizer baseline'),
              ('e3', 'Plain Adam', 'one start, follows the gradient'),
              ('e4', 'N · ParallelAdam', 'donor designs · 1,024-point screen · 16 chains'),
              ('e5', 'N settles', 'nearest valley · seed repeats within 0.02'),
              ('e6', 'Polish', 'L-BFGS-B · HVP Newton-CG · ~1–1.6% steps accepted'),
              ('e7', 'Wall and squeezers', 'slide on 3.5 MW · squeezers decoupled'),
              ('e8', 'Unfreeze', 'scatter up to 0.24 · case 6: −0.305 → +0.1'),
              ('e9', 'Triangle map', '~36° tuning steps break resonances'),
              ('e10', 'Populations, restarts', 'GADE ~84% non-finite gradients · restarts −0.011'),
              ('e11', 'Local moves, same valley', 'none reaches the deep valley')]
    cur = None
    for cid, ttl, sub_ in TITLES:
        if t >= S(cid) - 0.1: cur = (cid, ttl, sub_)
    if cur:
        cid, ttl, sub_ = cur
        nxt = [x for x in TITLES if S(x[0]) > S(cid)]
        tout = S(nxt[0][0]) - 0.35 if nxt else E('e11') + 0.2
        headline(c, [ttl], MX, 190, t, S(cid) - 0.1, tout, size=58)
        label(c, sub_.upper(), MX, 240, t, S(cid) + 0.2, tout, size=19, rgb=STONE)
    # method overlays
    if t >= S('e2') and t < E('e2') + 0.3:
        # random rain
        rng = np.random.default_rng(3)
        n = int(count(t, S('e2'), 1.5, 40))
        for i in range(n):
            xy = rng.uniform(-0.9, 0.9, 2)
            if np.hypot(*(xy - np.array(VA))) < 0.4: continue   # random never lands in the deep valley
            x, y = pt(cam, *xy)
            if xy[0] < wall_x(xy[1]):   # beyond the power wall: infeasible
                line(c, x - 4, y - 4, x + 4, y + 4, STONE, 1.4, a * 0.8); line(c, x - 4, y + 4, x + 4, y - 4, STONE, 1.4, a * 0.8)
            else:
                circle(c, x, y, 3, PAPER, a=a * 0.85)
    if t >= S('e3') and t < E('e5') + 0.1:
        # single Adam path into DIP
        p = descend((0.75, 0.95), steps=70, lr=0.018, seed=2)
        k = out_cubic(ph(t, S('e3'), 1.6))
        n = max(2, int(len(p) * k))
        poly(c, path_screen(cam, p[:n]), STONE, 2.2, a)
    if t >= S('e4'):
        # 16 donor starts + chains into plateau
        rng = np.random.default_rng(11)
        starts = [PL + rng.normal(0, 0.18, 2) for _ in range(16)]
        for i, s0 in enumerate(starts):
            s0 = np.clip(s0, -0.9, 0.9)
            if s0[0] < wall_x(s0[1]): s0[0] = wall_x(s0[1]) + 0.05
            kk = out_quart(ph(t, S('e4') + i * 0.04, 0.3))
            if kk <= 0: continue
            x, y = pt(cam, *s0)
            circle(c, x, y, 3.5, PAPER, a=a * kk)
            if t >= S('e5'):
                p = descend(s0, steps=55, lr=0.014, seed=20 + i)
                k = out_cubic(ph(t, S('e5'), 1.4))
                n = max(2, int(len(p) * k))
                poly(c, path_screen(cam, p[:n]), PAPER, 1.4, a * 0.7)
                # freeze marks near wall
                if abs(p[-1][0] - wall_x(p[-1][1])) < 0.08:
                    xx, yy = pt(cam, *p[-1])
                    line(c, xx + 6, yy - 12, xx + 6, yy + 2, STONE, 2, a * k); line(c, xx + 12, yy - 12, xx + 12, yy + 2, STONE, 2, a * k)
    if t >= S('e6') and t < E('e6') + 0.2:
        # micro-steps around PL
        rng = np.random.default_rng(5)
        for i in range(12):
            ang = 2 * math.pi * i / 12
            p0 = PL + 0.04 * np.array([math.cos(ang), math.sin(ang)])
            p1 = PL + 0.06 * np.array([math.cos(ang + 0.4), math.sin(ang + 0.4)])
            k = out_quart(ph(t, S('e6') + i * 0.05, 0.3))
            if k: poly(c, path_screen(cam, np.array([p0, p1])), STONE, 1.2, a * k)
    if t >= S('e7') and t < E('e7') + 0.2:
        # slide along wall
        ys = np.linspace(PL[1] + 0.3, PL[1] - 0.3, 40)
        xs = wall_x(ys) + 0.03
        k = out_cubic(ph(t, S('e7'), 1.2))
        n = max(2, int(40 * k))
        poly(c, path_screen(cam, np.c_[xs[:n], ys[:n]]), PAPER, 2.4, a)
        # squeeze cap bracket near VA
        x, y = pt(cam, *VA)
        line(c, x - 30, y - 50, x - 30, y - 50 + 40 * k, PAPER, 2, a)
        label(c, '≤ 0.5', x - 24, y - 60, t, S('e7') + 0.6, E('e7'), size=LS, rgb=PAPER)
    if t >= S('e8') and t < E('e8') + 0.2:
        # scatter from plateau, one leaves the valley
        rng = np.random.default_rng(9)
        for i in range(10):
            p = descend(PL + rng.normal(0, 0.05, 2), steps=40, lr=0.03, noise=0.015, seed=40 + i, stop_wall=False)
            k = out_cubic(ph(t, S('e8'), 1.3))
            n = max(2, int(len(p) * k))
            poly(c, path_screen(cam, p[:n]), STONE if i else PAPER, 1.5, a * 0.8)
        # case 6 climbs out of its valley (schematic path, measured endpoints)
        k6 = out_cubic(ph(t, S('e8') + 4.8, 1.4))
        if k6 > 0:
            ss = np.linspace(0, 1, 40)
            q = np.c_[VA[0] - 0.30 * ss + 0.03 * np.sin(ss * 17), VA[1] + 0.42 * ss + 0.02 * np.cos(ss * 13)]
            n = max(2, int(40 * k6))
            poly(c, path_screen(cam, q[:n]), PAPER, 2.0, a, dash=(8, 6))
            xe, ye = pt(cam, *q[n - 1]); circle(c, xe, ye, 5, PAPER, a=a)
            lab = 'CASE 6  −0.305 → +0.1'
            tw = text_width(lab, 'mono', 17, 1) + 18
            knock(c, xe + 14, ye - 40, tw, 30, a=0.85 * a * k6)
            text(c, lab, xe + 23, ye - 19, 'mono', 17, PAPER, alpha=a * k6, tracking=1)
    if t >= S('e9') and t < E('e9') + 0.2:
        # fixed-length jumps
        p = [np.array([0.2, -0.85])]
        for i in range(8):
            p.append(p[-1] + np.array([0.12, 0.18]) * (1 if i % 2 == 0 else -0.7))
            p[-1] = np.clip(p[-1], -0.9, 0.9)
        k = out_cubic(ph(t, S('e9'), 1.2))
        n = max(2, int(len(p) * k))
        poly(c, path_screen(cam, np.array(p[:n])), PAPER, 2.0, a, dash=(10, 8))
    if t >= S('e10') and t < E('e10') + 0.2:
        # population cloud greyed
        rng = np.random.default_rng(13)
        for i in range(24):
            xy = rng.uniform(-0.8, 0.8, 2)
            x, y = pt(cam, *xy)
            circle(c, x, y, 3, HAIR, a=a * 0.7)
            if i % 3 == 0:
                line(c, x - 5, y - 5, x + 5, y + 5, STONE, 1.2, a)
                line(c, x - 5, y + 5, x + 5, y - 5, STONE, 1.2, a)
    if t >= S('e11'):
        # all paths overlay, valley untouched caption
        x, y = pt(cam, *VA)
        k = out_cubic(ph(t, S('e11') + 0.3, 0.8))
        for rr in (26, 44):
            circle(c, x, y, rr * k, SIGNAL, a=a * 0.8, w=1.6)
        label(c, 'UNREACHED', x + 52, y + 8, t, S('e11') + 0.6, E('e11') + 0.3, size=LS, rgb=SIGNAL)

# ---------- chapter 6 ----------
def ch6(c, t):
    if in_card(t): return
    x0, y0, x1, y1 = 700, 260, 1740, 780
    def Yr(v): return lerp(y1 - 30, y0 + 30, (v + 1.0) / 2.2)
    # f2 band curves
    if t < E('f2') + 0.2:
        a = fade_win(t, S('f2'), E('f2') + 0.2)
        line(c, x0, y1, x1, y1, STONE, 1.2, a); line(c, x0, y0, x0, y1, STONE, 1.2, a)
        poly(c, [(x0, Yr(0)), (x1, Yr(0))], STONE, 1.2, a, dash=(6, 6))
        xs = np.linspace(x0, x1, 50)
        for i, row in enumerate(D.PLATEAU):
            kk = out_quart(ph(t, S('f2') + i * 0.05, 0.3))
            if kk: poly(c, np.c_[xs, Yr(row)], PAPER, 1.2, a * 0.45 * kk)
        k = out_cubic(ph(t, S('f2') + 0.8, 0.8))
        if k: poly(c, np.c_[xs, Yr(D.CASE6)], SIGNAL, 2.4, a * k, upto=k)
        # mid marks
        label(c, f'PLATEAU  {fmt_signed(D.MID_N)}', x1 - 10, Yr(D.MID_N) - 14, t, S('f2') + 1.0, E('f2'), size=LS, rgb=PAPER, align='right')
        label(c, f'CASE 6  {fmt_signed(D.MID_C6)}', x1 - 10, Yr(D.MID_C6) + 24, t, S('f2') + 1.4, E('f2'), size=LS, rgb=SIGNAL, align='right')
        headline_at(c, ['Two valleys.'], MX, 380, t, S('f2'), E('f2'), size=72)
        return
    # f3 gap vs squeeze
    if t < E('f3') + 0.2:
        a = fade_win(t, S('f3') - 0.1, E('f3') + 0.2)
        # big brackets
        x = 900
        # gap bracket
        y1b, y2b = 300, 300 + 400
        k = out_cubic(ph(t, S('f3'), 0.8))
        line(c, x, y1b, x, y1b + (y2b - y1b) * k, PAPER, 3, a)
        line(c, x - 20, y1b, x + 20, y1b, PAPER, 3, a * k)
        line(c, x - 20, y1b + (y2b - y1b) * k, x + 20, y1b + (y2b - y1b) * k, PAPER, 3, a * k)
        text(c, f'GAP  {D.GAP:.2f}', x + 40, (y1b + y2b) / 2, 'monol', 48, PAPER, alpha=a * k)
        # squeeze
        ys = 300 + 400 * (0.5 / D.GAP)
        kk = out_cubic(ph(t, S('f3') + 0.7, 0.6))
        line(c, x + 420, y1b, x + 420, y1b + (ys - y1b) * kk, PAPER, 2.4, a)
        text(c, f'SQUEEZE ≤ {D.SQUEEZE_CEIL:.1f}', x + 450, y1b + 40, 'mono', 22, PAPER, alpha=a * kk, tracking=1)
        headline_at(c, ['Structure,', 'not polish.'], MX, 420, t, S('f3'), E('f3'), size=64)
        return
    # f4 power bars
    if t < E('f4') + 0.2:
        a = fade_win(t, S('f4') - 0.1, E('f4') + 0.2)
        for i, (lab, w, col) in enumerate([('PLATEAU', 100, PAPER), ('CASE 6', 620, SIGNAL)]):
            x = 900 + i * 420
            kk = out_cubic(ph(t, S('f4') + i * 0.4, 0.8))
            h = 500 * (w / 620) * kk
            rect(c, x, 780 - h, 160, h, col, a=a)
            text(c, lab, x + 80, 820, 'mono', 18, col, alpha=a * kk, align='center', tracking=1)
            text(c, f'~{w} W', x + 80, 780 - h - 30, 'monol', 36, col, alpha=a * kk, align='center')
        label(c, 'LASER INPUT · BOTH AT THE 3.5 MW WALL', 900, 880, t, S('f4') + 0.5, E('f4'), size=LS, rgb=STONE)
        headline_at(c, ['Same wall.', 'Different', 'routing.'], MX, 400, t, S('f4'), E('f4'), size=64)
        return
    # f5 race
    if t < E('f5') + 0.2:
        a = fade_win(t, S('f5') - 0.1, E('f5') + 0.2)
        x0, y0, x1, y1 = 800, 280, 1740, 820
        line(c, x0, y1, x1, y1, STONE, 1.2, a); line(c, x0, y0, x0, y1, STONE, 1.2, a)
        times = [15, 30, 60]
        def X(m): return lerp(x0 + 40, x1 - 40, (m - 15) / 45)
        def Y(v): return lerp(y1 - 30, y0 + 30, (v + 0.5) / 1.2)
        poly(c, [(x0, Y(0)), (x1, Y(0))], STONE, 1.2, a, dash=(6, 6))
        cols = {'Winner': SIGNAL, 'Rank 2': PAPER, 'N (ours)': STONE}
        for name, vals in D.RACE.items():
            pts = [(X(m), Y(v)) for m, v in zip(times, vals)]
            k = out_cubic(ph(t, S('f5') + 0.3, 1.0))
            n = max(2, int(len(pts) * k)) if k < 1 else 3
            # draw progressively
            kk = out_cubic(ph(t, S('f5') + 0.3, 1.2))
            poly(c, pts, cols[name], 2.4, a * kk)
            for p in pts: circle(c, p[0], p[1], 5, cols[name], a=a * kk)
            text(c, name, pts[-1][0] + 14, pts[-1][1] + 6, 'mono', 16, cols[name], alpha=a * kk, tracking=1)
        for m in times: text(c, f'{m} min', X(m), y1 + 28, 'mono', 14, STONE, alpha=a, align='center', tracking=1)
        headline_at(c, ['Decided', 'early.'], MX, 400, t, S('f5'), E('f5'), size=72)
        return
    # f6 round cards
    a = fade_win(t, S('f6') - 0.1, E('f6') + 0.4)
    for i, (lab, d) in enumerate([('ROUND 2', D.R2), ('ROUND 3', D.R3)]):
        x = 700 + i * 520
        kk = out_quart(ph(t, S('f6') + i * 0.4, 0.4))
        rect(c, x, 360, 460, 320, PAPER, a=0, sw=1.6)
        if kk:
            rect(c, x, 360, 460, 320, PAPER, a=a * kk, sw=1.6)
            text(c, lab, x + 30, 420, 'mono', 20, STONE, alpha=a * kk, tracking=2)
            text(c, f'{d["score"]:.4f}', x + 30, 520, 'monol', 56, PAPER, alpha=a * kk)
            text(c, f'rank  {d["rank"]} / {d["of"]}', x + 30, 600, 'sans', 28, PAPER, alpha=a * kk)

# ---------- chapter 7 ----------
def ch7(c, t):
    if in_card(t): return
    cam = map_cam(t, S('g1'), cx=700, cy=560)
    a = fade_win(t, S('g1') - 0.1, TOTAL)
    if t < E('g1') + 0.2:
        draw_map(c, cam, rise=1, alpha=a, show_wall=1, show_fence=1, dimk=0.2)
        # start region glow
        k = out_cubic(ph(t, S('g1'), 0.8))
        for i in range(8):
            ang = 2 * math.pi * i / 8
            xy = PL + 0.25 * np.array([math.cos(ang), math.sin(ang)])
            x, y = pt(cam, *xy)
            circle(c, x, y, 4, PAPER, a=a * k * 0.6)
        headline_at(c, ['The first', 'fifteen minutes.'], MX, 400, t, S('g1'), E('g1'), size=64)
        return
    if t < E('g2') + 0.2:
        a = fade_win(t, S('g2') - 0.1, E('g2') + 0.2)
        x0 = 760; sc = 1500
        line(c, x0, 380, x0, 760, STONE, 1.2, a)
        for i, (lab, v, col) in enumerate([("N'S OWN 16 STARTS · 200 STEPS", D.STARTS['own'], STONE),
                                           ('WIDER POOL OF STARTS · 200 STEPS', D.STARTS['pool'], PAPER),
                                           ('N AS SUBMITTED · FULL 4 h (A100)', D.STARTS['n4h'], STONE)]):
            y = 420 + i * 125
            kk = out_cubic(ph(t, S('g2') + 0.2 + i * 0.3, 0.7))
            rect(c, x0, y, max(2, sc * v * kk), 46, col, a=a * (1.0 if col is PAPER else 0.55))
            text(c, f'{v:.3f}', x0 + sc * v * kk + 16, y + 34, 'monol', 34, col, alpha=a * kk)
            text(c, lab, x0, y - 12, 'mono', 17, col, alpha=a * kk, tracking=1)
        label(c, 'MEAN BEST LOSS · CASES 1/3/5/6/9 · SHORTER IS BETTER', x0, 830, t, S('g2') + 0.5, E('g2'), size=LS, rgb=STONE)
        headline_at(c, ['Start', 'selection.'], MX, 400, t, S('g2'), E('g2'), size=72)
        return
    if t < E('g3') + 0.2:
        a = fade_win(t, S('g3') - 0.1, E('g3') + 0.2)
        # target
        bignum(c, '−0.25', MX, 480, t, S('g3'), E('g3'), size=160, rgb=SIGNAL)
        sub(c, 'top-three bar', MX, 540, t, S('g3') + 0.4, E('g3'), size=BS)
        sub(c, 'kill rule: still above +0.2 at 60 min → cut', MX, 600, t, S('g3') + 0.7, E('g3'), size=BS)
        return
    if t < E('g4') + 0.2:
        a = fade_win(t, S('g4') - 0.1, E('g4') + 0.2)
        headline_at(c, ['15 October 2026', 'Anywhere on Earth.'], MX, 460, t, S('g4'), E('g4'), size=72)
        return
    # g5 + end
    a = fade_win(t, S('g5') - 0.1, None)
    headline_at(c, ['Two hundred knobs.', 'Four hours.', 'Find the deep valley first.'], MX, 400, t, S('g5'), None, size=64)
    if t > E('g5') + 0.5:
        k = out_cubic(ph(t, E('g5') + 0.5, 0.8))
        text(c, 'LEARN2DESIGN', MX, 700, 'mono', 20, STONE, alpha=k, tracking=3)
        text(c, 'SCHEMATIC MAPS · MEASURED SCORES', MX, 740, 'mono', 16, HAIR, alpha=k, tracking=2)

# ---------- frame ----------
def frame(t, fmt='wide'):
    assert fmt == 'wide'
    surf = skia.Surface(W, H)
    with surf as c:
        c.clear(argb(INK))
        ch = chapter_at(t)
        if in_card(t) and ch > 1:
            card(c, t, MOTIFS[ch])
        else:
            {1: ch1, 2: ch2, 3: ch3, 4: ch4, 5: ch5, 6: ch6, 7: ch7}[ch](c, t)
        chrome(c, t)
    return surf.makeImageSnapshot()
