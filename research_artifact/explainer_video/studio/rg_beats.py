"""Ruggedness dial, beats 1-7: one toy landscape morphs from a bowl to an egg carton; each driver is added on screen
while the voice names it, and cold-start drops show what it does to the share that reaches the best basin."""
import math
import numpy as np
import skia
from core import text, argb, mix, lerp, clamp, ph, out_expo, inout_cubic, path_of, PAPER, STONE, HAIR, SIGNAL, OURS, INK
import rg_script as S
import rg_world as RW
import rg_land as L

W, H = 1920, 1080
BOWL = RW.P()
CARTON = RW.P(osc=0.7, sharp=0.45)

def pen(rgb, w, a=1.0):
    p = skia.Paint(AntiAlias=True, Color=argb(rgb, a), StrokeWidth=w); p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeCap(skia.Paint.kRound_Cap); return p

def heads(c, lt, T0, items, y=150, size=64):
    """One headline per cue, replaced at the next cue."""
    ts = [S.local(cid, T0) for cid, _ in items] + [1e9]
    for i, (cid, s) in enumerate(items):
        k = out_expo(ph(lt, ts[i] - 0.2, 0.5)); a = k * (1 - ph(lt, ts[i + 1] - 0.5, 0.3))
        if a > 0: text(c, s, W / 2, y + (1 - k) * 24, 'serif', size, PAPER, alpha=a, align='center')

def stat(c, v, a, x=110, y=830, label='of cold starts reach the best basin'):
    """The measured toy share, big; appears once a drop has settled."""
    if v is None or a <= 0: return
    text(c, f'{round(100 * v)} %', x, y, 'serif', 96, PAPER, alpha=a)
    for i, ln in enumerate(label.split('|')): text(c, ln, x, y + 48 + 38 * i, 'sans', 30, STONE, alpha=a)

def world(c, p, cm=None, drops=(), alpha=1.0, stat_xy=(110, 830), label='of cold starts|reach the best basin'):
    """Surface plus any drops [(u, a)]; the last settled drop's share goes to the stat."""
    cm = cm or RW.cam(); RW.surface(c, cm, p, alpha)
    shown = None
    for u, a in drops:
        if a <= 0 or u < 0: continue
        v, _ = RW.drop(c, cm, p, min(u, 1.0), a=a)
        if v is not None: shown = (v, a * clamp((u - 1.0) / 0.15))
    if shown: stat(c, shown[0], shown[1], *stat_xy, label=label)
    return cm

def dropu(lt, t0, d=3.0): return (lt - t0) / d if lt >= t0 else -1

# ---------------------------------------------------------------- beat 1: bowl vs carton
def b_bowl(c, lt, dur, T0):
    heads(c, lt, T0, [('r1', 'One valley: the start does not matter'), ('r2', 'Many basins: the start decides')])
    t2 = S.local('r2', T0); m = inout_cubic(ph(lt, t2 + 0.3, 2.4)); p = RW.blend(BOWL, CARTON, m)
    d1 = dropu(lt, S.word_t('r1', T0, 'drop a marble')); d2 = dropu(lt, S.word_t('r2', T0, 'whichever') - 0.4)
    world(c, p, RW.cam(az=-12 + 6 * lt / dur), [(d1, 1 - ph(lt, t2, 0.3)), (d2, 1.0)])

# ---------------------------------------------------------------- beat 2: waves (with the phasor inset)
def airy_plot(c, x, y, w, h, Fs, a=1.0, mark=None, cols=None):
    """r(phi) over two periods for each F; mark = phase of the moving dot."""
    xs = np.linspace(0, 4 * math.pi, 600)
    for i, F in enumerate(Fs):
        r = L.airy(xs - math.pi, F); pts = np.c_[x + xs / xs[-1] * w, y + h - r * h]
        c.drawPath(path_of(pts), pen((cols or [PAPER])[i], 3.5 if i == len(Fs) - 1 else 2.5, a))
    c.drawLine(x, y + h + 6, x + w, y + h + 6, pen(HAIR, 2, a))
    if mark is not None:
        ph_ = mark % (4 * math.pi); r = float(L.airy(np.array(ph_ - math.pi), Fs[-1]))
        c.drawCircle(x + ph_ / (4 * math.pi) * w, y + h - r * h, 9, skia.Paint(AntiAlias=True, Color=argb(OURS, a)))

def phasor(c, x, y, R, phi, a=1.0):
    c.drawCircle(x, y, R, pen(HAIR, 2.5, a))
    px, py = x + R * math.cos(phi), y - R * math.sin(phi)
    c.drawLine(x, y, px, py, pen(PAPER, 3, a)); c.drawCircle(px, py, 10, skia.Paint(AntiAlias=True, Color=argb(OURS, a)))
    text(c, 'e', x - 34, y + R + 78, 'serifi', 64, PAPER, alpha=a); text(c, 'iφ', x - 6, y + R + 44, 'serifi', 40, PAPER, alpha=a)

def b_waves(c, lt, dur, T0):
    heads(c, lt, T0, [('w1', 'Waves: phases enter as a circle'), ('w2', 'Each resonance is a valley')])
    k1 = inout_cubic(ph(lt, 0.8, 3.5)); k2 = inout_cubic(ph(lt, S.word_t('w2', T0, 'couple'), 2.0))
    p = RW.P(osc=0.55 * k1, sharp=0.15, c2=k2)
    world(c, p, RW.cam(az=-10, cx=1100, dist=6.2))
    a = ph(lt, 0.4, 0.5); phi = 2.2 * lt
    phasor(c, 300, 390, 95, phi, a)
    text(c, 'Light vs length', 140, 640, 'sans', 30, STONE, alpha=a)
    airy_plot(c, 140, 670, 340, 150, [2.0], a, mark=phi + math.pi)

# ---------------------------------------------------------------- beat 3: sharpness
def b_sharp(c, lt, dur, T0):
    heads(c, lt, T0, [('s1', 'High finesse: knife-edge valleys'), ('s2', 'Deep designs tolerate ≈ 3 fm')])
    k = inout_cubic(ph(lt, S.word_t('s1', T0, 'high-finesse'), 3.5)); p = RW.P(osc=0.55, sharp=0.15 + 0.6 * k)
    d = dropu(lt, S.local('s2', T0) + 0.6)
    world(c, p, RW.cam(az=-8, cx=1100, dist=6.2), [(d, 1.0)])
    a = ph(lt, 0.3, 0.5); F = 10 ** (0.75 + 2.0 * k)
    text(c, 'Light vs length', 140, 330, 'sans', 30, STONE, alpha=a)
    airy_plot(c, 140, 360, 340, 200, [2.0, F], a, cols=[HAIR, PAPER])
    a2 = ph(lt, S.local('s2', T0), 0.5)
    if a2 > 0:
        cx = 140 + 340 * 0.25; c.drawLine(cx - 10, 600, cx + 10, 600, pen(SIGNAL, 3, a2))
        text(c, '≈ 3 fm', cx, 650, 'sans', 34, SIGNAL, alpha=a2, align='center')

# ---------------------------------------------------------------- beat 4: walls
def b_walls(c, lt, dur, T0):
    heads(c, lt, T0, [('c1', 'Power caps fence off the map'), ('c2', 'Feasible islands')])
    k = inout_cubic(ph(lt, S.word_t('c1', T0, 'caps'), 3.0)); p = RW.P(osc=0.4, sharp=0.3, walls=0.45 * k)
    d = dropu(lt, S.local('c2', T0) + 0.3)
    world(c, p, RW.cam(az=-6, cx=1080, dist=6.0), [(d, 1.0)])
    a = ph(lt, S.word_t('c1', T0, 'caps') + 1.0, 0.5)
    if a > 0:
        r = skia.Rect.MakeXYWH(110, 300, 44, 30); c.drawRect(r, skia.Paint(Color=argb(mix(HAIR, STONE, 0.45), a)))
        for i in range(5): c.drawLine(110 + 9 * i, 330, 119 + 9 * i, 300, pen(mix(STONE, PAPER, 0.25), 1.5, a))
        c.drawRect(r, pen(PAPER, 3, a))
        text(c, 'Over the power cap', 170, 325, 'sans', 32, PAPER, alpha=a)

# ---------------------------------------------------------------- beat 5: hidden switches
def toggle(c, x, y, name, left, right, on, a):
    text(c, name, x, y, 'sans', 34, PAPER, alpha=a)
    for i, s in enumerate((left, right)):
        xx = x + 140 + 150 * i; sel = (on > 0.5) == bool(i)
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(xx, y - 34, 136, 46), 23, 23)
        c.drawRRect(rr, skia.Paint(AntiAlias=True, Color=argb(OURS if sel else HAIR, a * (1 if sel else 0.6))))
        text(c, s, xx + 68, y - 1, 'sans', 28, INK if sel else STONE, alpha=a, align='center')

def b_switch(c, lt, dur, T0):
    heads(c, lt, T0, [('d1', 'Hidden switches'), ('d2', 'Each pattern: its own family of valleys')])
    t0 = S.word_t('d1', T0, 'mirror'); n = 3 * inout_cubic(ph(lt, t0, S.local('d2', T0) + 2.5 - t0))
    p = RW.P(osc=0.3, sharp=0.2, switches=n)
    d = dropu(lt, S.word_t('d2', T0, 'never flip') - 0.5)
    world(c, p, RW.cam(az=-8, cx=1100, dist=6.2), [(d, 1.0)])
    a1 = ph(lt, t0, 0.5); a2 = ph(lt, S.word_t('d1', T0, 'a mass'), 0.5)
    if a1 > 0: toggle(c, 140, 400, 'Mirror', 'wall', 'open', (lt * 0.6) % 2 > 1, a1)
    if a2 > 0: toggle(c, 140, 490, 'Mass', 'light', 'heavy', (lt * 0.6 + 0.5) % 2 > 1, a2)

# ---------------------------------------------------------------- beat 6: overparameterisation
def b_over(c, lt, dur, T0):
    heads(c, lt, T0, [('o1', 'Overparameterisation pushes back'), ('o2', 'More directions, more ways around')])
    t2 = S.local('o2', T0); k = inout_cubic(ph(lt, t2, 3.0)); p = RW.P(osc=0.55, sharp=0.35, switches=2, over=k)
    d1 = dropu(lt, 0.6, 2.6); d2 = dropu(lt, t2 + 3.2, 2.4)
    world(c, p, RW.cam(az=-6 - 4 * lt / dur, cx=1060, dist=6.0), [(d1, 1 - ph(lt, t2, 0.3)), (d2, 1.0)])

# ---------------------------------------------------------------- beat 7: symmetry
SYM = RW.P(osc=0.45, sharp=0.3, sym=1)
def b_sym(c, lt, dur, T0):
    heads(c, lt, T0, [('y1', 'Symmetry: every valley has a twin'), ('y2', 'Harmless copies')])
    k = ph(lt, S.word_t('y1', T0, 'swap'), 1.0); cm = RW.cam(az=-4, dist=6.0)
    base = RW.P(osc=0.45, sharp=0.3)
    if k < 1: world(c, base, cm, alpha=1.0)
    if k > 0:
        c.saveLayerAlpha(None, int(255 * k)); world(c, SYM, cm); c.restore()
    a = ph(lt, S.word_t('y1', T0, 'mirror twin'), 0.6)
    if a > 0:
        ys = np.linspace(-1, 1, 60); z = L.h(np.zeros(60), ys, SYM) * RW.ZS + 0.02
        sx, sy, _ = cm.project(np.c_[np.zeros(60), ys, z]); dp = pen(PAPER, 2.5, 0.7 * a)
        dp.setPathEffect(skia.DashPathEffect.Make([10, 10], 0)); c.drawPath(path_of(np.c_[sx, sy]), dp)
        bx, by = RW.argbest(RW.key(SYM))
        for xx in (bx, -bx): RW.mark(c, cm, (xx, by), SYM, SIGNAL, a)
    a2 = ph(lt, S.local('y2', T0), 0.5)
    if a2 > 0: text(c, 'Either twin is just as good', 150, 900, 'sans', 36, PAPER, alpha=a2)
