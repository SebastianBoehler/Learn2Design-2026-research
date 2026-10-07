"""frame(t, fmt) -> skia.Image. Pure function of time + format."""
import math
import numpy as np
import skia
from core import *
import data as D
from timeline import BEATS, TOTAL, SEED, beat_at, FPS, start_of

RNG = np.random.default_rng(SEED)
KNOB_BASE = RNG.uniform(-2.4, 2.4, 256)
KNOB_AMP = RNG.uniform(0.5, 1.6, 256)
KNOB_W = RNG.uniform(0.8, 2.2, 256)
KNOB_PH = RNG.uniform(0, 2 * np.pi, 256)
WOB_MODES = [(RNG.uniform(0.6, 1.8), RNG.uniform(1.5, 4.0), RNG.uniform(0, 6.28)) for _ in range(4)]


# ============================================================== layout
class Layout:
    def __init__(self, fmt):
        self.fmt = fmt
        self.V = fmt == 'vertical'
        if self.V:
            self.W, self.H = 1080, 1920
            self.mx, self.top, self.bot = 84, 92, 1920 - 84
            self.hs, self.bs, self.ls = 92, 40, 26
            self.tx, self.ty, self.tw = 84, 330, 912
            self.chart = (150, 860, 790, 1560)
            self.strip = (150, 720, 930, 840)
        else:
            self.W, self.H = 1920, 1080
            self.mx, self.top, self.bot = 120, 70, 1080 - 58
            self.hs, self.bs, self.ls = 76, 30, 18
            self.tx, self.ty, self.tw = 120, 262, 600
            self.chart = (800, 250, 1600, 820)
            self.strip = (800, 250, 1760, 360)

def lines_for(L, wide, vert):
    return vert if L.V else wide


# ============================================================== chrome
BADGE = {
    'SCHEMATIC': ('SCHEMATIC · ILLUSTRATIVE', False),
    'MEASURED': ('MEASURED · ' + D.PROV, True),
    'MEASURED+BOUND': ('MEASURED · ' + D.PROV + '  +  SCHEMATIC BOUND', True),
    'SURFACE': ('SCHEMATIC SURFACE · MEASURED DEPTHS', True),
    'OFFICIAL': ('OFFICIAL ROUND 2 RESULT', True),
}

def chrome(c, L, t):
    i, b, lt = beat_at(t)
    k = out_quart(ph(t, 0.15, 0.2))
    s = L.ls * 0.9
    y = L.top
    # beat index snaps per beat
    kb = out_quart(ph(lt, 0.0, 5 / 30)) if i > 0 else k
    x = L.mx
    x += text(c, f'{i + 1:02d}', x, y, 'mono', s, PAPER, alpha=kb, tracking=s * .06)
    text(c, '  —  ' + b[3], x + (1 - kb) * -8, y, 'mono', s, STONE, alpha=kb, tracking=s * .06)
    text(c, 'LEARN2DESIGN · NEURIPS 2026', L.W - L.mx, y, 'mono', s, STONE, alpha=k, tracking=s * .06, align='right')
    # badge
    badge_key, t_badge = b[4], 0.25
    if b[0] == 'score':              # stays SCHEMATIC until the ÷ Voyager morph lands on measured ratios
        badge_key, t_badge = ('SCHEMATIC', 0.25) if lt < 2.0 else ('MEASURED', 2.0)
    label_txt, solid = BADGE[badge_key]
    bs = L.ls * 0.82
    w = text_width(label_txt, 'mono', bs, bs * .06) + 22
    by = L.bot - 30
    kb2 = out_quart(ph(lt, t_badge, 5 / 30)) if i > 0 else k
    if b[0] == 'score' and lt < 2.0: kb2 = 1.0
    if solid:
        rect(c, L.mx, by, w, 30, PAPER, a=kb2)
        text(c, label_txt, L.mx + 11, by + 20.5, 'mono', bs, INK, alpha=kb2, tracking=bs * .06)
    else:
        rect(c, L.mx + .5, by + .5, w, 29, STONE, a=kb2, sw=1)
        text(c, label_txt, L.mx + 11, by + 20.5, 'mono', bs, STONE, alpha=kb2, tracking=bs * .06)
    # progress rule
    n = len(BEATS); segw = 26 if not L.V else 30; gap = 6
    x0 = L.W - L.mx - n * segw - (n - 1) * gap
    for j in range(n):
        xx = x0 + j * (segw + gap)
        rect(c, xx, by + 14, segw, 2, HAIR, a=k)
        f = 1.0 if j < i else (lt / b[2] if j == i else 0.0)
        if f > 0: rect(c, xx, by + 14, segw * f, 2, PAPER, a=k)

def construction_grid(c, L, t, k_in, k_out=0.0):
    if k_in <= 0 or k_out >= 1: return
    cols = 12
    gx0, gx1 = L.mx, L.W - L.mx
    for j in range(cols + 1):
        x = gx0 + (gx1 - gx0) * j / cols
        poly(c, [(x, L.top + 40), (x, L.bot - 60)], GRID, 1, 1.0, start=k_out, upto=k_in)


# ============================================================== text blocks
def head_and_sub(c, L, lt, wide, vert, t_in, t_out, sub=None, sub_in=None, sub_v=None):
    lines = lines_for(L, wide, vert)
    headline(c, lines, L.tx, L.ty, lt, t_in, t_out, size=L.hs)
    if sub:
        sl = lines_for(L, sub, sub_v or sub)
        y = L.ty + len(lines) * L.hs * 1.06 + L.bs * 0.9
        for j, s in enumerate(sl):
            headline(c, [s], L.tx, y + j * L.bs * 1.35, lt, sub_in + j * 0.1, t_out, size=L.bs,
                     rgb=STONE, family='sans', dur=0.36)


# ============================================================== beat 1: ripple
def ripple_center(L):
    return (540, 1250) if L.V else (1270, 560)

def strain(lt):
    env = inout_sine(ph(lt, 0.9, 1.4)) * (1 - inout_sine(ph(lt, 5.0, 0.6)))
    return 0.16 * math.sin(2 * math.pi * 0.85 * (lt - 0.9)) * env

def splitter_pos(L):
    return (250, 1460) if L.V else (980, 820)

def b_ripple(c, L, lt):
    cx, cy = ripple_center(L)
    h = strain(lt)
    sp = 56
    k_draw = inout_cubic(ph(lt, 0.0, 1.1))
    k_out = inout_cubic(ph(lt, 5.25, 0.6))
    def warp(x, y):
        r2 = ((x - cx) ** 2 + (y - cy) ** 2) / (520 ** 2)
        w = np.exp(-r2)
        return cx + (x - cx) * (1 + h / 2 * w), cy + (y - cy) * (1 - h / 2 * w)
    xs = np.arange(cx % sp - sp, L.W + sp, sp)
    ys = np.arange(cy % sp - sp, L.H + sp, sp)
    yy = np.linspace(-sp, L.H + sp, 90)
    xx = np.linspace(-sp, L.W + sp, 140)
    for x in xs:
        px, py = warp(np.full_like(yy, x), yy)
        d = abs(x - cx) / L.W
        poly(c, np.c_[px, py], HAIR, 1, 0.45 if (not L.V and x < 760) else 0.8, upto=clamp(k_draw * 1.6 - d), start=k_out)
    for y in ys:
        px, py = warp(xx, np.full_like(xx, y))
        d = abs(y - cy) / L.H
        poly(c, np.c_[px, py], HAIR, 1, 0.8, upto=clamp(k_draw * 1.6 - d), start=k_out)
    # ring of test particles -> collapses to the beam splitter at the end
    R = 150 if not L.V else 170
    kc = inout_quint(ph(lt, 5.25, 0.75))
    sx, sy = splitter_pos(L)
    ocx, ocy = lerp(cx, sx, kc), lerp(cy, sy, kc)
    Rr = R * (1 - kc)
    k_ring = inout_cubic(ph(lt, 0.5, 0.8))
    circle(c, ocx, ocy, Rr, STONE, a=0.6, w=1, upto=k_ring)
    th = np.linspace(0, 2 * np.pi, 121)
    ex = ocx + Rr * np.cos(th) * (1 + h / 2)
    ey = ocy + Rr * np.sin(th) * (1 - h / 2)
    poly(c, np.c_[ex, ey], SIGNAL, 2.5, 1, upto=k_ring)
    for j in range(24):
        a = 2 * np.pi * j / 24
        kd = out_quart(ph(lt, 0.6 + j * 0.02, 0.2))
        circle(c, ocx + Rr * math.cos(a) * (1 + h / 2), ocy + Rr * math.sin(a) * (1 - h / 2), 4.2 * kd + 2 * kc, PAPER)
    if kc > 0.6:
        circle(c, ocx, ocy, 7 * kc, SIGNAL)
    # labels
    lx, ly = cx - R, cy + R + 70
    label(c, 'RING OF TEST PARTICLES', lx, ly, lt, 1.0, 5.1, size=L.ls)
    label(c, '\u2194 STRETCH   \u2195 SQUEEZE   (EXAGGERATED)', lx, ly + L.ls * 1.6, lt, 1.5, 5.1, size=L.ls, rgb=SIGNAL)
    head_and_sub(c, L, lt,
                 ['A passing', 'gravitational wave', 'stretches space.'],
                 ['A passing gravitational', 'wave stretches space.'],
                 0.35, 5.15,
                 sub=['Detectors hear an', 'unimaginably tiny stretch.'], sub_in=2.1,
                 sub_v=['Detectors hear an unimaginably', 'tiny stretch.'])


# ============================================================== beat 2: detector
def L_geom(L):
    sx, sy = splitter_pos(L)
    if L.V:
        return dict(sx=sx, sy=sy, east=900, north=800, laser=(sx - 140, sy), pd=(sx, sy + 120), trace=(sx + 170, 820, 560, 90))
    return dict(sx=sx, sy=sy, east=1700, north=250, laser=(sx - 150, sy), pd=(sx, sy + 118), trace=(1180, 330, 520, 110))

def draw_L(c, G, k_arms=1.0, k_parts=1.0, dE=0.0, dN=0.0, a=1.0, scale=1.0, origin=None, lt=0.0, pulses=0.0, flick=0.0, labels=None):
    """The detector, drawable at any scale around `origin` (for docking)."""
    sx, sy = G['sx'], G['sy']
    def P(x, y):
        if origin is None: return x, y
        ox, oy, tx, ty = origin
        return tx + (x - ox) * scale, ty + (y - oy) * scale
    w = lambda v: max(1.0, v * (scale ** 0.5))
    ex = G['east'] + dE; ny = G['north'] - dN
    # arms: vacuum tube walls (hairlines) + beam
    g = 11
    poly(c, [P(sx + 22, sy - g), P(ex - 8, sy - g)], STONE, w(1), a, upto=k_arms)
    poly(c, [P(sx + 22, sy + g), P(ex - 8, sy + g)], STONE, w(1), a, upto=k_arms)
    poly(c, [P(sx - g, sy - 22), P(sx - g, ny + 8)], STONE, w(1), a, upto=k_arms)
    poly(c, [P(sx + g, sy - 22), P(sx + g, ny + 8)], STONE, w(1), a, upto=k_arms)
    poly(c, [P(sx, sy), P(ex, sy)], PAPER, w(2), a, upto=k_arms)
    poly(c, [P(sx, sy), P(sx, ny)], PAPER, w(2), a, upto=k_arms)
    # laser + feed beam
    lx, ly = G['laser']
    kp = k_parts
    if kp > 0:
        x0, y0 = P(lx - 34, ly - 20); x1, y1 = P(lx + 34, ly + 20)
        poly(c, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], PAPER, w(1.5), a, upto=kp)
        poly(c, [P(lx + 34, ly), P(sx, sy)], STONE, w(1.5), a, upto=kp)
        # splitter: 45deg plate
        poly(c, [P(sx - 18, sy + 18), P(sx + 18, sy - 18)], PAPER, w(3.5), a, upto=kp)
        # mirrors
        poly(c, [P(ex + 6, sy - 26), P(ex + 6, sy + 26)], PAPER, w(6), a * kp, cap='butt')
        poly(c, [P(sx - 26, ny - 6), P(sx + 26, ny - 6)], PAPER, w(6), a * kp, cap='butt')
        # photodetector
        px, py = G['pd']
        poly(c, [P(sx, sy), P(px, py - 16)], STONE, w(1.5), a, upto=kp)
        x0, y0 = P(px - 22, py - 16); x1, y1 = P(px + 22, py + 16)
        poly(c, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], PAPER, w(1.5), a, upto=kp)
        if flick > 0.01:
            cxp, cyp = P(px, py)
            circle(c, cxp, cyp, (9 + 26 * flick) * scale, SIGNAL, a=0.18 * a)
            circle(c, cxp, cyp, (7 + 4 * flick) * scale, SIGNAL, a=a * min(1, flick * 1.4))
    # light pulses (physics: linear in time)
    if pulses > 0:
        for arm, (x0, y0, x1, y1) in enumerate([(sx, sy, ex, sy), (sx, sy, sx, ny)]):
            Lr = math.hypot(x1 - x0, y1 - y0)
            for k in range(7):
                f = ((lt * 520 + k * Lr / 3.5) % (2 * Lr)) / Lr
                f = f if f <= 1 else 2 - f
                circle(c, *P(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f), 3.2 * scale ** .5, PAPER, a=a * pulses)

def b_detector(c, L, lt):
    G = L_geom(L)
    k_arms = inout_cubic(ph(lt, 0.0, 1.0))
    k_parts = inout_cubic(ph(lt, 0.9, 0.8))
    pulses = out_cubic(ph(lt, 1.8, 0.5))
    hw = 0.0
    env = inout_sine(ph(lt, 3.2, 0.6)) * (1 - inout_sine(ph(lt, 6.4, 0.6)))
    hw = math.sin(2 * math.pi * 0.95 * (lt - 3.2)) * env
    amp = 46 if not L.V else 34
    flick = abs(hw)
    draw_L(c, G, k_arms, k_parts, dE=hw * amp, dN=-hw * amp, lt=lt, pulses=pulses, flick=flick)
    s = L.ls
    sx, sy = G['sx'], G['sy']
    lx, ly = G['laser']
    label(c, 'LASER', lx - 34, ly + 48, lt, 1.3, 7.5, size=s)
    label(c, 'SPLITTER', sx + 28, sy - 22, lt, 1.4, 7.5, size=s)
    label(c, 'ARM', (sx + G['east']) / 2, sy - 24, lt, 1.5, 7.5, size=s)
    label(c, 'MIRROR', G['east'] - 64, sy + 52, lt, 1.6, 7.5, size=s) if not L.V else label(c, 'MIRROR', G['east'] - 40, sy - 38, lt, 1.6, 7.5, size=s)
    label(c, 'MIRROR', sx + 40, G['north'] + 6, lt, 1.7, 7.5, size=s)
    label(c, 'PHOTODETECTOR', G['pd'][0] - 22, G['pd'][1] + 48, lt, 1.8, 7.5, size=s)
    # output trace: history of the flicker
    tx, ty, tw, th = G['trace']
    ktr = inout_cubic(ph(lt, 2.4, 0.6))
    k_tr_out = inout_cubic(ph(lt, 7.3, 0.4))
    if ktr > 0:
        poly(c, [(tx, ty + th), (tx + tw, ty + th)], HAIR, 1, 1, upto=ktr, start=k_tr_out)
        label(c, 'PHOTODETECTOR OUTPUT', tx, ty - 10, lt, 2.5, 7.3, size=s * .9)
        label(c, 'TIME \u2192', tx + tw, ty + th + 26, lt, 2.6, 7.3, size=s * .8, align='right')
        span = 5.0
        ts = np.linspace(max(2.4, lt - span), lt, 160)
        if lt > 2.45:
            env_s = np.array([inout_sine(ph(q, 3.2, 0.6)) * (1 - inout_sine(ph(q, 6.4, 0.6))) for q in ts])
            v = np.abs(np.sin(2 * np.pi * 0.95 * (ts - 3.2))) * env_s
            xs = tx + tw * (ts - (lt - span)) / span
            poly(c, np.c_[xs, ty + th - v * (th - 6)], SIGNAL, 2, 1 - k_tr_out)
    if lt > 3.2 and lt < 6.8:
        label(c, '\u2194 ARMS UNBALANCED', sx + (220 if not L.V else 150), sy + 56, lt, 3.4, 6.8, size=s, rgb=SIGNAL)
    head_and_sub(c, L, lt, ['Two arms.', 'One flicker', 'of light.'], ['Two arms.', 'One flicker of light.'],
                 0.4, 7.45, sub=['The stretch unbalances the', 'arms, and light leaks out.'], sub_in=3.4,
                 sub_v=['The stretch unbalances the arms,', 'and light leaks out.'])


# ============================================================== chart
class Chart:
    """Log-frequency chart. lam: 0 = absolute noise (SCHEMATIC), 1 = log10 ratio to Voyager."""
    def __init__(self, rect, lam):
        self.x0, self.y0, self.x1, self.y1 = rect
        self.lam = lam
        lo = lerp(-0.65, -1.15, lam); hi = lerp(2.25, 1.15, lam)
        self.lo, self.hi = lo, hi
    def X(self, u):
        return self.x0 + (np.asarray(u) - D.U[0]) / (D.U[-1] - D.U[0]) * (self.x1 - self.x0)
    def Y(self, v):
        return self.y1 - (np.asarray(v) - self.lo) / (self.hi - self.lo) * (self.y1 - self.y0)
    def curve(self, ratio):
        V = D.voyager_schematic(D.U)
        return np.c_[self.X(D.U), self.Y(V * (1 - self.lam) + ratio)]
    def voyager(self):
        V = D.voyager_schematic(D.U)
        return np.c_[self.X(D.U), self.Y(V * (1 - self.lam))]

def chart_rect(L, k_strip=0.0):
    a, b = L.chart, L.strip
    return tuple(lerp(p, q, k_strip) for p, q in zip(a, b))

TICKS = [(20, '20'), (50, '50'), (100, '100'), (200, '200'), (500, '500'), (1000, '1k'), (2000, '2k'), (5000, '5k Hz')]

def x_axis(c, L, ch, lt, t_in, t_out=None, alpha=1.0):
    ka = inout_cubic(ph(lt, t_in, 0.5))
    ko = inout_cubic(ph(lt, t_out, 0.3)) if t_out is not None else 0
    poly(c, [(ch.x0, ch.y1), (ch.x1, ch.y1)], STONE, 1.25, alpha, upto=ka, start=ko)
    for j, (f, s) in enumerate(TICKS):
        x = float(ch.X(math.log10(f)))
        kt = ph(lt, t_in + 0.25 + j * 0.04, 0.12)
        if kt > 0 and ko < 1:
            line(c, x, ch.y1, x, ch.y1 + 8, STONE, 1, alpha * kt * (1 - ko))
        label(c, s, x - 6, ch.y1 + 30 + (6 if L.V else 0), lt, t_in + 0.25 + j * 0.04, t_out, size=L.ls * .9, rgb=STONE)
    label(c, 'PITCH · Hz · LOG SCALE', ch.x0, ch.y1 + 66 + (10 if L.V else 0), lt, t_in + 0.6, t_out, size=L.ls * .85, rgb=HAIR if False else STONE)

def y_ruler(c, L, ch, lt, t_in, t_out=None):
    s = L.ls * .85
    rows = [(1, '+1', '10\u00d7 NOISIER'), (0, '0', 'VOYAGER'), (-1, '\u22121', '10\u00d7 QUIETER')]
    for j, (v, n, d) in enumerate(rows):
        y = float(ch.Y(v))
        ti = t_in + j * 0.12
        kt = ph(lt, ti, 0.2)
        ko = ph(lt, t_out, 0.2) if t_out is not None else 0
        if v != 0 and kt > 0 and ko < 1:
            poly(c, [(ch.x0, y), (ch.x1, y)], GRID if not L.V else GRID, 1, 1, upto=kt, start=ko)
        label(c, n, ch.x0 - 16, y + s * .35, lt, ti, t_out, size=s * 1.15, rgb=PAPER if v == 0 else STONE, align='right')
        if not L.V:
            label(c, d, ch.x0 - 16, y + s * .35 + s * 1.5, lt, ti + 0.05, t_out, size=s * .8, rgb=STONE, align='right')


def voy_label_pos(ch):
    v = ch.voyager()
    j = int(np.argmax(v[:, 1]))       # lowest point on screen of the dashed reference
    return float(v[j, 0]), float(v[j, 1]) + 40

# ============================================================== beat 3: noise
def dock(L):
    # the instrument docks as an icon at the chart's top-centre (clear of both curves): "this curve = this machine"
    cx = (L.chart[0] + L.chart[2]) / 2 + 40
    if L.V: return (cx, L.chart[1] + 95, 0.13)
    return (cx, L.chart[1] + 95, 0.12)

def b_noise(c, L, lt):
    G = L_geom(L)
    kd = inout_quint(ph(lt, 0.0, 0.8))
    tx, ty, sc = dock(L)
    origin = (G['sx'], G['sy'], lerp(G['sx'], tx, kd), lerp(G['sy'], ty, kd))
    draw_L(c, G, scale=lerp(1, sc, kd), origin=origin, pulses=1 - kd)
    ch = Chart(L.chart, 0.0)
    x_axis(c, L, ch, lt, 0.3)
    label(c, 'NOISE FLOOR \u2191  (LOG SCALE)', ch.x0, ch.y0 - 26, lt, 0.8, None, size=L.ls * .85)
    poly(c, [(ch.x0, ch.y0), (ch.x0, ch.y1)], STONE, 1.25, 1, upto=inout_cubic(ph(lt, 0.45, 0.5)))
    kv = inout_cubic(ph(lt, 1.5, 1.2))
    poly(c, ch.voyager(), PAPER, 2, 1, upto=kv, dash=(9, 7))
    vp = voy_label_pos(ch)
    label(c, 'VOYAGER', vp[0], vp[1], lt, 2.6, None, size=L.ls, rgb=PAPER, align='center')
    label(c, 'REFERENCE DESIGN', vp[0], vp[1] + L.ls * 1.4, lt, 2.7, None, size=L.ls * .85, align='center')
    kdz = inout_cubic(ph(lt, 2.9, 1.2))
    cu = ch.curve(D.ONE_RUN)
    poly(c, cu, PAPER, 3, 1, upto=kdz)
    label(c, 'ONE DESIGN', cu[-1][0] - 8, cu[-1][1] - 22, lt, 4.0, None, size=L.ls, rgb=PAPER, align='right')
    head_and_sub(c, L, lt, ['Every design', 'has a noise', 'floor.'], ['Every design has', 'a noise floor.'],
                 0.6, 6.55, sub=['Lower is quieter. Voyager,', 'a human design, is the', 'benchmark.'], sub_in=3.3,
                 sub_v=['Lower is quieter. Voyager, a human', 'design, is the benchmark.'])


# ============================================================== beat 4: score
def b_score(c, L, lt):
    tx, ty, sc = dock(L)
    G = L_geom(L)
    k_dock_out = inout_cubic(ph(lt, 0.2, 0.35))
    if k_dock_out < 1:
        draw_L(c, G, scale=sc, origin=(G['sx'], G['sy'], tx, ty), k_arms=1 - k_dock_out, k_parts=1 - k_dock_out)
    lam = inout_quint(ph(lt, 0.5, 1.5))
    ch = Chart(L.chart, lam)
    x_axis(c, L, ch, lt, -5)
    ky = 1 - inout_cubic(ph(lt, 0.4, 0.4))
    if ky > 0: poly(c, [(ch.x0, ch.y0), (ch.x0, ch.y1)], STONE, 1.25, 1, start=1 - ky)
    label(c, 'NOISE FLOOR \u2191  (LOG SCALE)', ch.x0, ch.y0 - 26, lt, -1, 0.4, size=L.ls * .85)
    label(c, '\u00f7 VOYAGER', ch.x0, ch.y0 - 26, lt, 0.45, 2.3, size=L.ls * 1.25, rgb=PAPER)
    label(c, 'HEIGHT = log\u2081\u2080( NOISE \u00f7 VOYAGER )', ch.x0, ch.y0 - 26, lt, 2.4, None, size=L.ls * .85)
    y_ruler(c, L, ch, lt, 2.0)
    # voyager -> sea level
    poly(c, ch.voyager(), PAPER, 2, 1, dash=(9, 7))
    vlab_a = 1 - ph(lt, 0.4, 0.15)
    vp = voy_label_pos(ch)
    if vlab_a > 0:
        text(c, 'VOYAGER', vp[0], vp[1], 'mono', L.ls, PAPER, alpha=vlab_a, tracking=L.ls * .06, align='center')
        text(c, 'REFERENCE DESIGN', vp[0], vp[1] + L.ls * 1.4, 'mono', L.ls * .85, STONE, alpha=vlab_a, tracking=L.ls * .06, align='center')
    label(c, 'VOYAGER = SEA LEVEL', ch.x1 - 8, float(ch.Y(0)) + 30, lt, 2.1, 4.9, size=L.ls * .85, align='right')
    cu = ch.curve(D.ONE_RUN)
    # area between curve and sea level
    ka = ph(lt, 2.1, 0.3)
    if ka > 0:
        pts = np.vstack([cu, [[cu[-1][0], float(ch.Y(0))], [cu[0][0], float(ch.Y(0))]]])
        c.drawPath(path_of(pts, close=True), fill(STONE, 0.10 * ka))
    kcol = ph(lt, 4.0, 1.0, inout_cubic)
    poly(c, cu, PAPER, 3, lerp(1, 0.35, kcol))
    lab_a = 1 - ph(lt, 0.4, 0.15)
    if lab_a > 0:
        text(c, 'ONE DESIGN', cu[-1][0] - 8, cu[-1][1] - 22, 'mono', L.ls, PAPER, alpha=lab_a, tracking=L.ls * .06, align='right')
    label(c, 'ONE MEASURED RUN · CASE 1', ch.x1 - 8, float(ch.Y(1.0)) - 14, lt, 2.2, None, size=L.ls * .85, rgb=PAPER, align='right')
    # 50 samples -> mean
    mean = float(D.ONE_RUN.mean())
    ym = float(ch.Y(mean))
    kc = inout_cubic(ph(lt, 4.0, 1.0))
    for j in range(50):
        kd = out_quart(ph(lt, 2.6 + j * 0.018, 0.15))
        if kd <= 0: continue
        x, y = cu[j]
        circle(c, x, lerp(y, ym, kc), 3.4 * kd, PAPER)
    label(c, '50 FREQUENCIES', cu[0][0], cu[0][1] - 22, lt, 2.7, 4.0, size=L.ls * .85, rgb=PAPER)
    km = inout_cubic(ph(lt, 4.95, 0.5))
    poly(c, [(ch.x0, ym), (ch.x1, ym)], PAPER, 2.5, 1, upto=km)
    v = count(lt, 5.0, 1.0, mean)
    if lt >= 5.0:
        nx = ch.x1 + 24 if not L.V else ch.x1 + 18
        ns = 56 if not L.V else 44
        text(c, fmt_signed(v), nx, ym + ns * .35, 'monol', ns, PAPER, alpha=out_quart(ph(lt, 5.0, 0.15)))
        label(c, 'SCORE = MEAN HEIGHT', nx, ym + ns * .35 + L.ls * 1.8, lt, 5.3, None, size=L.ls * .8, rgb=PAPER)
        label(c, 'LOWER IS BETTER \u2193', nx, ym + ns * .35 + L.ls * 3.3, lt, 5.6, None, size=L.ls * .8)
    head_and_sub(c, L, lt, ['The score is', 'elevation.'], ['The score is', 'elevation.'],
                 0.5, 7.5, sub=['Average height above Voyager,', 'over 20 Hz \u2013 5 kHz.'], sub_in=2.6,
                 sub_v=['Average height above Voyager,', 'over 20 Hz \u2013 5 kHz.'])


# ============================================================== beat 5: knobs
def knob_field(L):
    if L.V: return dict(x0=190, y0=990, cols=12, rows=17, dx=64, dy=38, r=14)
    return dict(x0=830, y0=470, cols=20, rows=10, dx=47, dy=40, r=13)

def wobble(lt, u):
    k = inout_sine(ph(lt, 2.4, 0.6)) * (1 - inout_sine(ph(lt, 6.4, 0.8)))
    s = np.zeros_like(u)
    for a, f, p in WOB_MODES:
        s += 0.09 * np.sin(a * 4 * (u - 1.3) + p + f * (lt - 2.4))
    return s * k

def b_knobs(c, L, lt):
    kst = inout_quint(ph(lt, 0.05, 0.8))
    ch = Chart(chart_rect(L, kst), 1.0)
    # old chart furniture leaves
    x_axis(c, L, Chart(L.chart, 1.0), lt, -5, t_out=0.0)
    y_ruler(c, L, Chart(L.chart, 1.0), lt, -5, t_out=0.0)
    label(c, 'HEIGHT = log\u2081\u2080( NOISE \u00f7 VOYAGER )', L.chart[0], L.chart[1] - 26, lt, -1, 0.0, size=L.ls * .85)
    poly(c, ch.voyager(), PAPER, 1.5, 1, dash=(9, 7))
    cu = ch.curve(D.ONE_RUN + wobble(lt, D.U))
    poly(c, cu, PAPER, 2.5, lerp(0.35, 1.0, kst))
    label(c, 'SCORE RESPONDS', ch.x0, ch.y0 - 14, lt, 1.0, 7.5, size=L.ls * .85)
    F = knob_field(L)
    n = 0
    for i in range(F['rows']):
        for j in range(F['cols']):
            x = F['x0'] + j * F['dx']; y = F['y0'] + i * F['dy']
            t0 = 0.75 + (i + j) * 0.035
            kd = inout_cubic(ph(lt, t0, 0.35))
            ko = inout_cubic(ph(lt, 7.2 + (i + j) * 0.008, 0.25))
            if kd <= 0 or ko >= 1: n += 1; continue
            circle(c, x, y, F['r'], STONE, a=1 - ko, w=1.1, upto=kd)
            mv = inout_sine(ph(lt, 2.4, 0.6)) * (1 - inout_sine(ph(lt, 6.4, 0.8)))
            ang = KNOB_BASE[n] + mv * KNOB_AMP[n] * math.sin(KNOB_W[n] * (lt - 2.4) * 2.2 + KNOB_PH[n])
            kn = out_quart(ph(lt, t0 + 0.25, 0.15)) * (1 - ko)
            if kn > 0:
                line(c, x, y, x + math.sin(ang) * F['r'] * .8, y - math.cos(ang) * F['r'] * .8, PAPER, 1.6, kn)
            n += 1
    fy = F['y0'] + F['rows'] * F['dy']
    label(c, '\u2248200 CONTINUOUS PARAMETERS', F['x0'] - F['r'], F['y0'] - 34 - L.ls * 1.6, lt, 1.2, 7.3, size=L.ls, rgb=PAPER)
    label(c, 'POWERS · REFLECTIVITIES · LENGTHS · PHASES · SQUEEZING', F['x0'] - F['r'], F['y0'] - 34, lt, 1.35, 7.3, size=L.ls * .8) if not L.V else \
        label(c, 'POWERS · MIRRORS · LENGTHS · PHASES', F['x0'] - F['r'], F['y0'] - 34, lt, 1.35, 7.3, size=L.ls * .8)
    # budget bar
    by = fy + (20 if not L.V else 50)
    bw = (F['cols'] - 1) * F['dx'] + 2 * F['r']
    bx = F['x0'] - F['r']
    kb = inout_cubic(ph(lt, 3.6, 0.4)); kbo = inout_cubic(ph(lt, 7.3, 0.3))
    poly(c, [(bx, by), (bx + bw, by)], HAIR, 6, 1, upto=kb, start=kbo, cap='butt')
    kf = ph(lt, 3.9, 2.6, inout_sine)
    if kf > 0 and kbo < 1:
        poly(c, [(bx, by), (bx + bw * kf, by)], PAPER, 6, 1, start=kbo, cap='butt')
    hrs = 4 * kf
    label(c, 'COMPUTE BUDGET', bx, by + 34, lt, 3.7, 7.3, size=L.ls * .85)
    if lt >= 3.7 and lt < 7.5:
        hh = int(hrs); mm = int((hrs - hh) * 60)
        text(c, f'{hh}:{mm:02d} / \u22484:00 h', bx + bw, by + 34, 'mono', L.ls * .85, PAPER,
             alpha=out_quart(ph(lt, 3.7, .15)) * (1 - ph(lt, 7.3, .15)), tracking=1, align='right')
    head_and_sub(c, L, lt, ['~200 knobs.', 'One search', 'algorithm.'], ['~200 knobs.', 'One search algorithm.'],
                 0.45, 7.45, sub=['You submit the search,', 'not the design.'], sub_in=4.2,
                 sub_v=['You submit the search, not the design.'])


# ============================================================== beats 6+7: evidence + limit
def level_x(ch):
    return float(ch.X(math.log10(190))), float(ch.X(D.U[-1]))

def evidence(c, L, lt, ch, dim=0.0, gap_out=None):
    """Shared drawing for beat 6 (lt from 0) and beat 7 (lt offset by beat-6 duration)."""
    s = L.ls
    for j in range(11):
        if j == 5: kd = 1.0  # the case-1 run from beat 4 is already on screen
        else: kd = inout_cubic(ph(lt, 0.8 + j * 0.07, 0.7))
        poly(c, ch.curve(D.PLATEAU[j]), STONE, 1.4, lerp(0.75, 0.3, dim), upto=kd)
    kp = ph(lt, 1.6, 0.2)
    label(c, 'N366 FAMILY · 11 RUNS', ch.x1 - 8, float(ch.Y(D.PLATEAU[:, -1].max())) - 18, lt, 1.6, None, size=s * .85, rgb=PAPER, align='right')
    kc = inout_cubic(ph(lt, 2.5, 1.1))
    poly(c, ch.curve(D.CASE6), SIGNAL, 3, lerp(1, 0.45, dim), upto=kc)
    label(c, 'CASE-6', float(ch.X(D.U[30])), float(ch.Y(D.CASE6[30])) + 34, lt, 3.4, None, size=s, rgb=SIGNAL)
    # mid band
    xa, xb = level_x(ch)
    kb = ph(lt, 3.9, 0.3, out_cubic)
    if kb > 0:
        rect(c, xa, ch.y0, xb - xa, ch.y1 - ch.y0, PAPER, a=0.025 * kb)
        poly(c, [(xa, ch.y0), (xa, ch.y1)], HAIR, 1, 1, upto=kb)
    label(c, 'MID-BAND 190 Hz \u2013 5 kHz', xa + 10, ch.y0 + 22, lt, 4.0, None, size=s * .8)
    yN, yC = float(ch.Y(D.MID_N)), float(ch.Y(D.MID_C6))
    kn = inout_cubic(ph(lt, 4.4, 0.45))
    poly(c, [(xa, yN), (xb, yN)], PAPER, 2.5, 1, upto=kn)
    kcc = inout_cubic(ph(lt, 5.0, 0.45))
    poly(c, [(xa, yC), (xb, yC)], SIGNAL, 2.5, 1, upto=kcc)
    nx = ch.x1 + 24 if not L.V else ch.x1 + 16
    ns = 50 if not L.V else 40
    if lt >= 4.5:
        text(c, fmt_signed(count(lt, 4.5, 0.9, D.MID_N)), nx, yN + ns * .35, 'monol', ns, PAPER, alpha=out_quart(ph(lt, 4.5, .15)))
        label(c, 'PLATEAU', nx, yN + ns * .35 + s * 1.5, lt, 4.7, None, size=s * .8)
    if lt >= 5.1:
        text(c, fmt_signed(count(lt, 5.1, 0.9, D.MID_C6)), nx, yC + ns * .35, 'monol', ns, SIGNAL, alpha=out_quart(ph(lt, 5.1, .15)))
        label(c, 'BASIN', nx, yC + ns * .35 + s * 1.5, lt, 5.3, None, size=s * .8, rgb=SIGNAL)
    # gap rule
    gx = xb - (60 if not L.V else 40)
    kg = inout_cubic(ph(lt, 6.1, 0.5))
    poly(c, [(gx, yN), (gx, yN + (yC - yN) * kg)], PAPER, 1.5, 1)
    if kg > 0:
        line(c, gx - 8, yN, gx + 8, yN, PAPER, 1.5, 1)
    if kg >= 1:
        line(c, gx - 8, yC, gx + 8, yC, PAPER, 1.5, 1)
    gl = 'GAP \u2248 ' + f'{D.GAP:.2f}'
    gs = s * 1.25
    gw = text_width(gl, 'mono', gs, gs * .06)
    ky = (yN + yC) / 2 + 10
    kk = out_quart(ph(lt, 6.5, 5 / 30))
    if gap_out is not None: kk *= 1 - ph(lt, gap_out, 5 / 30)
    if kk > 0:
        rect(c, gx - 26 - gw, ky - gs * 1.05, gw + 20, gs * 1.5, INK, a=kk)
    label(c, gl, gx - 16, ky, lt, 6.5, gap_out, size=gs, rgb=PAPER, align='right')

def b_two(c, L, lt):
    kst = 1 - inout_quint(ph(lt, 0.0, 0.8))
    ch = Chart(chart_rect(L, kst), 1.0)
    x_axis(c, L, ch, lt, 0.5)
    y_ruler(c, L, ch, lt, 0.6)
    poly(c, ch.voyager(), PAPER, 2, 1, dash=(9, 7))
    label(c, 'HEIGHT = log\u2081\u2080( NOISE \u00f7 VOYAGER )', ch.x0, ch.y0 - 26, lt, 0.7, None, size=L.ls * .85)
    evidence(c, L, lt, ch)
    head_and_sub(c, L, lt, ['Same simulator.', 'Two very', 'different depths.'], ['Same simulator.', 'Two very different', 'depths.'],
                 0.45, 8.55, sub=['Plateau runs in grey. One run', '(case-6) breaks through.'], sub_in=3.0,
                 sub_v=['Plateau runs in grey. One run', '(case-6) breaks through.'])

def b_squeeze(c, L, lt):
    ch = Chart(L.chart, 1.0)
    T6 = BEATS[5][2]
    k_out = inout_cubic(ph(lt, 5.45, 0.4))
    if k_out >= 1:
        return
    c.save()
    if k_out > 0:
        # retract the whole chart upward behind a mask (no crossfade)
        c.clipRect(skia.Rect.MakeLTRB(0, 0, L.W, lerp(L.H, L.chart[1] - 120, k_out)))
    dim = inout_cubic(ph(lt, 0.0, 0.5))
    x_axis(c, L, ch, lt, -5)
    y_ruler(c, L, ch, lt, -5)
    poly(c, ch.voyager(), PAPER, 2, lerp(1, 0.45, dim), dash=(9, 7))
    text(c, 'HEIGHT = log\u2081\u2080( NOISE \u00f7 VOYAGER )', ch.x0, ch.y0 - 26, 'mono', L.ls * .85, STONE, tracking=L.ls * .05)
    evidence(c, L, lt + T6, ch, dim=dim, gap_out=T6 + 1.2)
    # perfect-squeeze bracket: plateau level pushed down by its ceiling (0.5), beside the gap rule
    xa, xb = level_x(ch)
    gx = xb - (60 if not L.V else 40)
    bx = gx - (34 if not L.V else 26)
    yN, yC = float(ch.Y(D.MID_N)), float(ch.Y(D.MID_C6))
    ks = inout_cubic(ph(lt, 0.8, 1.4))
    v = D.MID_N - D.SQUEEZE_CEIL * ks
    yv = float(ch.Y(v))
    s = L.ls
    if lt >= 0.8:
        poly(c, [(bx, yN), (bx, yv)], PAPER, 5, 1, cap='butt')
        line(c, bx - 10, yv, bx + 10, yv, PAPER, 2, 1)
        poly(c, [(xa, yv), (bx - 14, yv)], PAPER, 1.5, 0.9, dash=(3, 6))
    ml = 'PERFECT SQUEEZE \u2264 0.5'
    my = (yN + yv) / 2 + 6
    kl = out_quart(ph(lt, 1.3, 5 / 30))
    if kl > 0:
        mw = text_width(ml, 'mono', s * .9, s * .9 * .06)
        rect(c, bx - 30 - mw, my - s * 1.1, mw + 20, s * 1.6, INK, a=kl)
    label(c, ml, bx - 20, my, lt, 1.3, None, size=s * .9, rgb=PAPER, align='right')
    kr = inout_cubic(ph(lt, 2.5, 0.6))
    if kr > 0:
        poly(c, [(bx, yv), (bx, yv + (yC - yv) * kr)], SIGNAL, 5, 1, cap='butt', dash=(3, 4))
        rl = 'STILL \u2248 HALF THE GAP'
        ry = (yv + yC) / 2 + 6
        kl2 = out_quart(ph(lt, 2.9, 5 / 30))
        if kl2 > 0:
            rw = text_width(rl, 'mono', s * .9, s * .9 * .06)
            rect(c, bx - 30 - rw, ry - s * 1.1, rw + 20, s * 1.6, INK, a=kl2)
        label(c, rl, bx - 20, ry, lt, 2.9, None, size=s * .9, rgb=SIGNAL, align='right')
    c.restore()
    head_and_sub(c, L, lt, ['Polish can\u2019t', 'close it.'], ['Polish can\u2019t close it.'],
                 0.3, 5.3, sub=['Perfect squeezing recovers', '\u2264 0.5. The gap is \u2248 1.02.'], sub_in=2.2,
                 sub_v=['Perfect squeezing recovers \u2264 0.5.', 'The gap is \u2248 1.02.'])


# ============================================================== beats 8+9: terrain
PL = np.array([-0.72, 0.18]); BA = np.array([0.74, -0.12]); RD = 1.6

def rim(x, y):
    return 0.95 + 0.22 * ((x / RD) ** 2 + (y / RD) ** 2)

def terrain_z(x, y, s=1.0):
    r1 = np.hypot(x - PL[0], y - PL[1]); r2 = np.hypot(x - BA[0], y - BA[1])
    w1 = np.exp(-(r1 / 0.62) ** 4)
    w2 = np.exp(-(r2 / 0.40) ** 2.4)
    d1 = rim(*PL) - D.MID_N
    d2 = rim(*BA) - D.MID_C6
    tex = 0.035 * np.sin(5.3 * x + 2.1 * y) * np.sin(4.1 * y - 1.7 * x + 0.6) * np.clip(1 - w1 - w2, 0, 1)
    return rim(x, y) + tex - s * (d1 * w1 + d2 * w2)

class Cam:
    def __init__(self, L, yaw, pitch, dist, cx, cy, F, zs=0.42):
        self.yaw, self.pitch, self.dist, self.cx, self.cy, self.F, self.zs = yaw, pitch, dist, cx, cy, F, zs
    def proj(self, x, y, z):
        cy_, sy_ = math.cos(self.yaw), math.sin(self.yaw)
        x1 = x * cy_ - y * sy_
        y1 = x * sy_ + y * cy_
        zz = (np.asarray(z) - 0.2) * self.zs
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        Y = y1 * sp + zz * cp
        Z = y1 * cp - zz * sp + self.dist
        return self.cx + self.F * x1 / Z, self.cy - self.F * Y / Z, Z

def cam_for(L, t_land):
    """t_land: seconds since beat 8 start (continues through beat 9)."""
    k = inout_sine(ph(t_land, 0.0, 16.0))      # slow yaw across beats 8+9
    kp = inout_sine(ph(t_land, 0.0, 6.0))      # rise from low/close to readable
    if L.V:
        k9 = inout_sine(ph(t_land, 9.0, 1.4))   # beat 9: terrain settles lower to make room for the card
        return Cam(L, lerp(-1.30, -1.10, k), lerp(0.50, 0.82, kp), lerp(3.3, 3.7, kp) + 0.5 * k9, 540, lerp(1240, 1200, kp) + 210 * k9, 1050, zs=0.5)
    return Cam(L, lerp(-0.42, -0.12, k), lerp(0.50, 0.80, kp), lerp(3.15, 3.5, kp), 1200, lerp(640, 590, kp), 1040, zs=0.5)

def draw_terrain(c, L, cam, rise, dimk=0.0, t_draw=1.0):
    nrows, npts = 64, 170
    vs = np.linspace(RD, -RD, nrows)          # far -> near in camera-aligned coords
    for ri, v in enumerate(vs):
        half = math.sqrt(max(RD ** 2 - v ** 2, 0))
        if half < 0.05: continue
        u = np.linspace(-half, half, npts)
        # camera-aligned (u right, v forward) -> world
        cy_, sy_ = math.cos(cam.yaw), math.sin(cam.yaw)
        x = u * cy_ + v * sy_
        y = -u * sy_ + v * cy_
        frac = ri / (nrows - 1)
        rk = inout_cubic(clamp((rise - (1 - frac) * 0.45) / 0.55))  # far rows rise first
        if rk <= 0: continue
        z = terrain_z(x, y, s=rk)
        zf = rim(x, y) * (1 - rk) + z * rk if rk < 1 else z
        sx, sy, _ = cam.proj(x, y, z)
        pts = np.c_[sx, sy]
        # occlusion fill
        poly_fill = np.vstack([pts, [[sx[-1], L.H + 50], [sx[0], L.H + 50]]])
        c.drawPath(path_of(poly_fill, close=True), fill(INK, 1))
        depth_a = lerp(0.38, 0.95, frac) * (1 - dimk * 0.6)
        poly(c, pts, PAPER, 1.2, depth_a * min(1, rk * 2), upto=t_draw)
        below = z < 0
        if below.any() and rk > 0.6:
            idx = np.where(below)[0]
            runs = np.split(idx, np.where(np.diff(idx) > 1)[0] + 1)
            for r in runs:
                if len(r) < 2: continue
                a, b = max(r[0] - 1, 0), min(r[-1] + 1, npts - 1)
                poly(c, pts[a:b + 1], SIGNAL, 1.6, lerp(0.45, 1.0, frac) * (1 - dimk * 0.5) * clamp((rk - 0.6) / 0.4))

def pin(c, L, cam, xy, value, name, rgb, lt, t0, side=1):
    z = float(terrain_z(np.array([xy[0]]), np.array([xy[1]]))[0])
    px, py, _ = cam.proj(np.array([xy[0]]), np.array([xy[1]]), np.array([z]))
    px, py = float(px[0]), float(py[0])
    k = spring(ph(lt, t0, 0.8), zeta=0.55, omega=14)
    if ph(lt, t0, 0.8) <= 0: return
    stem = 150 if not L.V else 130
    top = py - stem * k
    line(c, px, py, px, top, rgb, 1.5, 1)
    circle(c, px, py, 5, rgb)
    circle(c, px, py, 11, rgb, a=0.9, w=1.2)
    s = L.ls
    ka = out_quart(ph(lt, t0 + 0.2, 0.2))
    al = 'left' if side > 0 else 'right'
    tx = px + 12 * side
    if ka > 0:
        bw = max(text_width(name, 'mono', s * .9, s * .9 * .06), text_width(fmt_signed(value), 'monol', s * 2.1)) + 16
        bx = tx - 8 if side > 0 else tx - bw + 8
        rect(c, bx, top - s * 1.1, bw, s * 4.0, INK, a=ka * 0.92)
    text(c, name, tx, top + 4, 'mono', s * .9, rgb, alpha=ka, tracking=s * .06, align=al)
    text(c, fmt_signed(value), tx, top + 4 + s * 2.2, 'monol', s * 2.1, rgb, alpha=ka, align=al)

def landscape_common(c, L, t_land, lt_beat, dimk=0.0):
    cam = cam_for(L, t_land)
    rise = clamp(0.2 + t_land / 1.5)
    draw_terrain(c, L, cam, rise, dimk=dimk)
    return cam

def b_landscape(c, L, lt):
    cam = landscape_common(c, L, lt, lt)
    pin(c, L, cam, PL, D.MID_N, 'N366 · PLATEAU', PAPER, lt, 2.4, side=-1)
    pin(c, L, cam, BA, D.MID_C6, 'CASE-6 · BASIN', SIGNAL, lt, 3.2, side=1)
    legend(c, L, lt, 4.2)
    head_and_sub(c, L, lt, ['The winning', 'designs live in a', 'different valley.'], ['The winning designs', 'live in a different', 'valley.'],
                 0.9, None)   # exit handled by beat 9 (continuity, no double exit)

def legend(c, L, lt, t0, t_out=None):
    s = L.ls * .8
    if L.V: x, y = L.mx, 1640
    else: x, y = L.mx, 800
    label(c, 'ELEVATION = SCORE  (MID-BAND)', x, y, lt, t0, t_out, size=s, rgb=PAPER)
    k = out_quart(ph(lt, t0 + 0.12, 0.15))
    if t_out is not None: k *= 1 - ph(lt, t_out, 0.15)
    if k > 0:
        rect(c, x, y + 18, 26, 2, PAPER, a=k); text(c, 'ABOVE VOYAGER (0)', x + 36, y + 25, 'mono', s, STONE, alpha=k, tracking=s * .06)
        rect(c, x, y + 44, 26, 2, SIGNAL, a=k); text(c, 'BELOW VOYAGER', x + 36, y + 51, 'mono', s, SIGNAL, alpha=k, tracking=s * .06)
    label(c, 'SURFACE SHAPE IS SCHEMATIC', x, y + 80, lt, t0 + 0.24, t_out, size=s * .9, rgb=STONE)

def bet_path(cam, k):
    n = 120
    ts = np.linspace(0, 1, n)
    mid = np.array([0.02, 0.55])
    pts = (1 - ts)[:, None] ** 2 * PL + 2 * ((1 - ts) * ts)[:, None] * mid + (ts ** 2)[:, None] * BA
    z = terrain_z(pts[:, 0], pts[:, 1]) + 0.05
    sx, sy, _ = cam.proj(pts[:, 0], pts[:, 1], z)
    return np.c_[sx, sy]

def b_bet(c, L, lt):
    T8 = BEATS[7][2]
    dimk = inout_cubic(ph(lt, 2.6, 0.8))
    cam = landscape_common(c, L, lt + T8, lt, dimk=dimk)
    pin(c, L, cam, PL, D.MID_N, 'N366 · PLATEAU', PAPER, lt + T8, 2.4, side=-1)
    pin(c, L, cam, BA, D.MID_C6, 'CASE-6 · BASIN', SIGNAL, lt + T8, 3.2, side=1)
    legend(c, L, lt + T8, 4.2, t_out=T8 + 2.4)
    kp = inout_cubic(ph(lt, 0.7, 1.8))
    pts = bet_path(cam, kp)
    poly(c, pts, SIGNAL, 3, 1, upto=kp, dash=(2, 10))
    if kp > 0.02:
        tp = trim_pts(pts, 0, kp)[-1]
        circle(c, tp[0], tp[1], 6, SIGNAL)
    # headline swap
    headline(c, lines_for(L, ['The winning', 'designs live in a', 'different valley.'], ['The winning designs', 'live in a different', 'valley.']),
             L.tx, L.ty, lt + T8, 0.9, T8 + 0.0, size=L.hs)
    head_and_sub(c, L, lt, ['The bet: find', 'the other valley.'], ['The bet: find', 'the other valley.'], 0.45, None,
                 sub=['An algorithm that gets over', 'the ridge, in four hours.'], sub_in=1.6,
                 sub_v=['An algorithm that gets over the', 'ridge, in four hours.'])
    # end card
    s = L.ls
    if L.V: x, y = L.mx, 700
    else: x, y = L.mx, 690
    rows = [('ROUND 2', f"SUBMISSION {D.R2['submission']} · SCORE {D.R2['score']:.4f} · RANK {D.R2['rank']}/{D.R2['of']}", PAPER),
            ('DEADLINE', '15 OCT 2026 AoE', SIGNAL),
            ('CHALLENGE', 'LEARN2DESIGN · NEURIPS 2026 · DIFFEROMETOR', STONE),
            ('HOSTS', 'T\u00dcBINGEN ARTIFICIAL SCIENTIST LAB', STONE)]
    for j, (k_, v_, col) in enumerate(rows):
        t0 = 3.0 + j * 0.18
        yy = y + j * s * 2.0
        kl = ph(lt, t0, 0.25, inout_cubic)
        poly(c, [(x, yy - s * 1.25), (x + (600 if not L.V else 912), yy - s * 1.25)], HAIR, 1, 1, upto=kl)
        label(c, k_, x, yy, lt, t0 + 0.05, None, size=s * .85)
        label(c, v_, x + (150 if not L.V else 170), yy, lt, t0 + 0.1, None, size=s * .85, rgb=col)
    ks = ph(lt, 4.1, 0.3)
    headline(c, ['Sebastian Boehler'], x, y + 4 * s * 2.0 + s * 1.6, lt, 4.0, None, size=s * 2.2, rgb=PAPER)


# ============================================================== frame
FNS = [b_ripple, b_detector, b_noise, b_score, b_knobs, b_two, b_squeeze, b_landscape, b_bet]

def frame(t, fmt='wide'):
    L = Layout(fmt)
    surf = skia.Surface(L.W, L.H)
    with surf as c:
        c.clear(argb(INK))
        # construction grid during chart beats (14 s -> 52 s)
        construction_grid(c, L, t, inout_cubic(ph(t, start_of('noise') + 0.2, 0.8)), inout_cubic(ph(t, start_of('landscape') - 0.6, 0.5)))
        i, b, lt = beat_at(t)
        FNS[i](c, L, lt)
        chrome(c, L, t)
    return surf.makeImageSnapshot()
