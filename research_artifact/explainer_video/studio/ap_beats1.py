"""Approach explainer, beats 1-4: the detector, knobs, one score, the landscape. Each beat draws one concept.
Signature: beat(c, lt, dur, T0) with lt the beat-local time and T0 the beat start (for cue-local timing)."""
import math
import numpy as np
import skia
from core import text, argb, mix, path_of, lerp, clamp, ph, out_cubic, out_expo, inout_cubic, inout_sine, \
    INK, PAPER, STONE, HAIR, SIGNAL, OURS
import ap_script as S
import ex_curve as E, ex_scenes as X, ex_flat as F, ex_hud as U

W, H = 1920, 1080

def pen(rgb, w, a=1.0, cap=True):
    p = skia.Paint(AntiAlias=True, Color=argb(rgb, a), StrokeWidth=w); p.setStyle(skia.Paint.kStroke_Style)
    if cap: p.setStrokeCap(skia.Paint.kRound_Cap)
    return p

def fillp(rgb, a=1.0): return skia.Paint(AntiAlias=True, Color=argb(rgb, a))

def headline(c, s, t, t0, y=170, size=84, rgb=PAPER, x=W / 2):
    k = out_expo(ph(t, t0, 0.5))
    if k > 0: text(c, s, x, y + (1 - k) * 28, 'serif', size, rgb, alpha=k, align='center')

# ---------------------------------------------------------------- the detector glyph (schematic Michelson)
BS = (820, 640); LASER = (470, 640); EX = (1520, 640); EY = (820, 300); PD = (820, 860)

def detector(c, t, draw=1.0, sx=1.0, sy=1.0, a=1.0, knobs=0.0):
    ex = (BS[0] + (EX[0] - BS[0]) * sx, EX[1]); ey = (EY[0], BS[1] - (BS[1] - EY[1]) * sy)
    k1, k2, k3 = (out_cubic(clamp(draw * 3 - i)) for i in range(3))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(LASER[0] - 90, LASER[1] - 34, 110, 68), 10, 10), fillp(PAPER, a * k1))
    if k1 > 0: c.drawLine(LASER[0] + 20, BS[1], lerp(LASER[0] + 20, BS[0], k1), BS[1], pen(SIGNAL, 4, a))
    c.drawLine(BS[0] - 34, BS[1] + 34, BS[0] + 34, BS[1] - 34, pen(PAPER, 6, a * k1))           # beam splitter
    if k2 > 0:
        c.drawLine(BS[0], BS[1], lerp(BS[0], ex[0], k2), BS[1], pen(SIGNAL, 4, a))
        c.drawLine(BS[0], BS[1], BS[0], lerp(BS[1], ey[1], k2), pen(SIGNAL, 4, a))
    for (mx, my), vert in ((ex, True), (ey, False)):                                             # end mirrors
        if vert: c.drawLine(mx + 8, my - 46, mx + 8, my + 46, pen(PAPER, 12, a * k2, False))
        else: c.drawLine(mx - 46, my - 8, mx + 46, my - 8, pen(PAPER, 12, a * k2, False))
    if k3 > 0:
        c.drawLine(BS[0], BS[1], BS[0], lerp(BS[1], PD[1] - 30, k3), pen(SIGNAL, 3, a * 0.7))
        c.drawCircle(PD[0], PD[1], 28, fillp(PAPER, a * k3))
    if knobs > 0:                                                                                # every part gets a knob
        for i, ((x, y), lab) in enumerate(((LASER, 'Laser power'), ((BS[0] - 120, BS[1] - 110), 'Beam splitter'),
                                           ((ex[0], ex[1] + 120), 'Mirror reflectivity'), ((ey[0] + 210, ey[1]), 'Arm length'),
                                           ((PD[0] + 200, PD[1]), 'Squeezing'))):
            k = out_cubic(ph(knobs, 0.12 * i, 0.3))
            if k <= 0: continue
            dx, dy = x + 0, y + (100 if (x, y) == LASER else 0)
            dial(c, dx, dy, 26, 0.9 + 1.7 * math.sin(t * 1.3 + i), a * k)
            text(c, lab, dx, dy + 66, 'sans', 32, STONE, alpha=a * k, align='center')
    return ex, ey

def dial(c, x, y, r, ang, a=1.0, rgb=PAPER):
    c.drawCircle(x, y, r, pen(STONE, 2.2, a)); c.drawCircle(x, y, r * 0.16, fillp(rgb, a))
    c.drawLine(x, y, x + r * 0.82 * math.sin(ang), y - r * 0.82 * math.cos(ang), pen(rgb, 3, a))

def b_detector(c, lt, dur, T0):
    detector(c, lt, draw=ph(lt, 0.2, 2.2))
    env = clamp((lt - 2.6) / 1.0) * (1 - clamp((lt - 8.5) / 1.5)); w = math.sin(2 * math.pi * 0.9 * (lt - 2.6))
    if env > 0:
        c.save(); c.drawPaint(fillp(INK, 0))
        for k in range(7):                                                                      # a ripple passing through
            r = ((lt - 2.6) * 380 + k * 260) % 1820
            c.drawCircle(-300, 1300, r + 600, pen(HAIR, 3, env * 0.8))
        c.restore()
        c.drawRect(skia.Rect.MakeWH(W, H), fillp(INK, 0.0))
        detector(c, lt, 1.0, 1 + 0.05 * w * env, 1 - 0.05 * w * env)
        k = out_cubic(ph(lt, 4.0, 0.5)) * env
        text(c, 'Arm length change: less than 1/100 of a proton', BS[0] + 350, BS[1] + 100, 'sans', 34, PAPER, alpha=k, align='center')
        text(c, 'shown exaggerated', BS[0] + 350, BS[1] + 146, 'sans', 28, STONE, alpha=k, align='center')
    headline(c, 'Can an algorithm design a better one?', lt, S.local('h2', T0) + 2.0)

# ---------------------------------------------------------------- knobs
GRID = (20, 10)

def dial_grid(c, t, k, x0=290, y0=290, sp=70, spy=62, r=19, a=1.0, seed=0):
    rng = np.random.default_rng(seed); angs = rng.uniform(-2.4, 2.4, GRID[0] * GRID[1])
    n = int(round(GRID[0] * GRID[1] * k))
    for i in range(n):
        q, rr = divmod(i, GRID[0]); dial(c, x0 + rr * sp, y0 + q * spy, r, angs[i] + 0.25 * math.sin(t * 0.7 + i), a)
    return n

def b_knobs(c, lt, dur, T0):
    k2 = S.local('k2', T0); out = inout_cubic(ph(lt, k2 - 0.4, 0.6))
    if out < 1: detector(c, lt, 1.0, a=1 - out, knobs=ph(lt, 0.3, 2.5))
    if lt > k2 - 0.2:
        n = dial_grid(c, lt, ph(lt, k2 - 0.2, 1.6, out_cubic))
        kb = out_cubic(ph(lt, k2 + 2.4, 0.5))
        text(c, f'{n} knobs' if n < 200 else 'About 200 knobs', W / 2, 190, 'serif', 84, PAPER, alpha=1 - kb, align='center')
        if kb > 0:                                                                              # one setting of all knobs
            r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(250, 252, 20 * 70 + 10, 10 * 62 + 14), 22, 22)
            c.drawRRect(r, pen(OURS, 4, kb))
            text(c, 'One setting of all of them = one design', W / 2, 190, 'serif', 72, OURS, alpha=kb, align='center')

# ---------------------------------------------------------------- one score
def noise_ref(f): return np.log10(0.6 * (40 / f) ** 4 + 1 + (f / 400) ** 1.4)

def b_score(c, lt, dur, T0):
    it = min(int(max(lt - 1.2, 0) / 2.2), 3); ph_ = (lt - 1.2) % 2.2 if lt > 1.2 else 0
    rng = np.random.default_rng(3 + it); amp = rng.uniform(-0.5, 0.45, 3)
    # left: the knobs (a compact block), middle: the simulator, right: noise vs reference, far right: the score axis
    for i in range(40):
        q, r = divmod(i, 8); dial(c, 150 + r * 52, 400 + q * 52, 15, 2.2 * math.sin(i * 1.7 + it * 2.1) + 0.2 * math.sin(lt * 3))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(620, 440, 220, 150), 18, 18), pen(PAPER, 3))
    text(c, 'Simulator', 730, 528, 'serif', 40, PAPER, align='center')
    for xa, xb in ((560, 610), (850, 900)):
        c.drawLine(xa, 515, xb, 515, pen(STONE, 3)); c.drawLine(xb - 12, 505, xb, 515, pen(STONE, 3)); c.drawLine(xb - 12, 525, xb, 515, pen(STONE, 3))
    px0, px1, py0, py1 = 940, 1500, 300, 760
    f = np.logspace(1, 3.7, 160); u = (np.log10(f) - 1) / 2.7
    ref = noise_ref(f); g = amp[0] + amp[1] * np.sin(u * 5 + amp[2] * 3) * 0.6
    des = ref + g * out_cubic(clamp(ph_ / 0.6))
    Y = lambda v: py1 - (v + 0.8) / 4.6 * (py1 - py0)
    c.drawLine(px0, py1, px1, py1, pen(STONE, 2)); c.drawLine(px0, py0, px0, py1, pen(STONE, 2))
    text(c, 'Frequency', (px0 + px1) / 2, py1 + 50, 'sans', 30, STONE, align='center')
    text(c, 'Noise', px0 - 20, py0 - 20, 'sans', 30, STONE)
    rp = np.c_[px0 + u * (px1 - px0), Y(ref)]; dp = np.c_[px0 + u * (px1 - px0), Y(des)]
    sp = pen(STONE, 3); sp.setPathEffect(skia.DashPathEffect.Make([10, 8], 0)); c.drawPath(path_of(rp), sp)
    c.drawPath(path_of(np.r_[rp, dp[::-1]], close=True), fillp(OURS, 0.14)); c.drawPath(path_of(dp), pen(OURS, 4))
    text(c, 'Reference', px1 + 12, Y(ref[-1]) + 10, 'sans', 28, STONE)
    ax = 1700; c.drawLine(ax, 330, ax, 760, pen(STONE, 2.5))                                     # the score axis (worse up)
    text(c, 'worse', ax, 310, 'sans', 30, STONE, align='center'); text(c, 'better', ax, 800, 'sans', 30, STONE, align='center')
    score = float(np.mean(g)) * out_cubic(clamp((ph_ - 0.5) / 0.6)); sy = 545 - score * 330
    c.drawCircle(ax, sy, 16, fillp(OURS)); text(c, 'Loss', ax + 34, sy + 12, 'sans', 34, PAPER)

# ---------------------------------------------------------------- the landscape: one knob, two knobs, two hundred
def b_landscape(c, lt, dur, T0):
    import arcade_world as AW, ex_table as TB
    l1 = S.local('l1', T0); l2 = S.local('l2', T0); two = S.local('l1b', T0) - 0.2
    if lt < two + 0.4:                                                     # one knob traces the curve
        a = 1 - ph(lt, two, 0.4); s = min(1.0, lt / max(two - 0.6, 1.0))
        c.saveLayerAlpha(None, int(255 * a))
        st = X.State(view=X.FULL, draw=s); P = F.scene(c, st, X.FULL)
        x = lerp(E.X0, E.X1, s); bx, by = P(x)
        c.drawCircle(bx, by - 14, 14, fillp(OURS)); dial(c, 220, 200, 46, -2.4 + 4.8 * s)
        text(c, 'One knob', 300, 214, 'sans', 40, PAPER)
        c.restore()
    if two <= lt < l2 + 0.6:                                               # two knobs: a landscape (tabletop hero shot)
        a = ph(lt, two, 0.4) * (1 - ph(lt, l2, 0.6)); rise = inout_cubic(ph(lt, two, 2.2))
        c.saveLayerAlpha(None, int(255 * a))
        cam = AW.cam(-14 + 10 * ph(lt, two, 6.0), 40, 4.6, 0.0, 0.2, -0.1); AW.wire(c, cam, rise=rise)
        dial(c, 200, 200, 40, -2 + 1.2 * math.sin(lt)); dial(c, 310, 200, 40, 1 + 1.1 * math.cos(lt * 0.8))
        text(c, 'Two knobs', 380, 214, 'sans', 40, PAPER)
        c.restore()
    if lt >= l2:                                                           # 200 knobs: back to the curve, valleys = good
        a = ph(lt, l2 + 0.2, 0.5); c.saveLayerAlpha(None, int(255 * a))
        st = X.State(view=X.FULL, deep=ph(lt, l2 + 2.0, 1.0)); F.scene(c, st, X.FULL); U.axis_hint(c)
        text(c, '200 knobs: same idea', W / 2, 190, 'serif', 72, PAPER, align='center')
        c.restore()
