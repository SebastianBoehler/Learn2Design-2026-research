"""Ruggedness dial, beats 8-9: the six measured problems on the dial (cold-start share that reaches the best basin),
then the twist: the dial alone does not say when donors help; shared structure does. Rates are measured
(post-competition testbeds, see out/ruggedness-sources.md); thumbnails are the toy tuned to each rate (schematic)."""
import functools, math
import numpy as np
import skia
from core import text, argb, mix, lerp, clamp, ph, out_expo, inout_cubic, path_of, PAPER, STONE, HAIR, SIGNAL, OURS, INK
from g3d import height_texture, img_of
import rg_script as S
import rg_land as L
from rg_beats import heads, pen

W, H = 1920, 1080
RATE = ['100 %', '84 %', '82 %', '53 %', '2 %', '≈ 0 %']
SHORT = ['Photonic demux, 20 nm', 'Quantum-optics graphs', 'Photonic demux, 40 nm', 'esQueranto quantum light',
         'Synthetic market', 'Interferometers, deep basin']
PARAMS = ['~25k smoothed pixels', 'dozens of parameters', '6.4k parameters', '19 parameters', '84 parameters', '~190 parameters, 2 h of cold starts']
DONOR = ['no room', 'no', 'yes (benchmark grid)', 'yes, strongly', 'yes', 'yes, decisively']
Y0, DY, BX, BW = 330, 108, 980, 380

@functools.lru_cache(8)
def thumb(i):
    p = dict(L.DEF, **L.PRESETS[i][4]); UU, VV = np.meshgrid(np.linspace(-1.6, 1.6, 320), np.linspace(1, -1, 200))
    Z = L.h(UU, VV, p); return img_of(height_texture(Z - Z.min() - 0.08, -0.6, 2.4, 0.1, 0.5, line_w=1.0, tint_full=0.06, tint_max=0.7))

def reveal(T0):
    w = lambda cid, s: S.word_t(cid, T0, s)
    return [w('m2', 'photonic'), w('m3', 'quantum'), w('m3', 'coarser'), w('m3', 'esqueranto'), w('m4', 'synthetic'), w('m4', 'interferometers')]

def table(c, lt, T0, shows, dim):
    """shows[i]: reveal time of row i; dim[i]: row alpha factor."""
    a0 = ph(lt, shows[0] - 0.6, 0.5)
    for s, x in (('Problem', 120), ('Cold starts that succeed', BX), ('Donors help', 1600)):
        text(c, s, x, Y0 - 70, 'sans', 28, STONE, alpha=a0)
    for i in range(6):
        k = out_expo(ph(lt, shows[i], 0.6)); a = k * dim[i]
        if a <= 0: continue
        y = Y0 + i * DY; v = L.PRESETS[i][2]
        c.drawImageRect(thumb(i), skia.Rect.MakeXYWH(120, y - 52, 130, 81), skia.SamplingOptions(skia.FilterMode.kLinear),
                        skia.Paint(Alphaf=a))
        text(c, SHORT[i], 280, y - 8 + (1 - k) * 14, 'sans', 36, PAPER, alpha=a)
        text(c, PARAMS[i], 280, y + 30, 'sans', 28, STONE, alpha=a)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(BX, y - 10, BW, 16), 8, 8), skia.Paint(AntiAlias=True, Color=argb(HAIR, a)))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(BX, y - 10, max(16, BW * v * k), 16), 8, 8),
                    skia.Paint(AntiAlias=True, Color=argb(OURS, a)))
        text(c, RATE[i], BX + BW + 24, y + 12, 'serif', 40, PAPER, alpha=a)
        text(c, DONOR[i], 1600, y + 10, 'serif' if i == 5 else 'sans', 32, PAPER if i == 5 else STONE, alpha=a)

def b_dial(c, lt, dur, T0):
    heads(c, lt, T0, [('m1', 'How many cold starts reach the best basin?')])
    t5 = S.local('m5', T0); f = ph(lt, t5, 0.6)
    table(c, lt, T0, reveal(T0), [1 - 0.65 * f if i < 5 else 1 for i in range(6)])

def curve(x, centre, depth=1.0):
    return 0.25 * np.sin(9 * x + 1) * 0.5 + 0.15 * np.cos(17 * x) * 0.4 - depth * np.exp(-((x - centre) / 0.05) ** 2) - 0.25 * np.exp(-((x - 0.25) / 0.09) ** 2)

def panel(c, x0, y0, w, title, centre_b, k, a):
    """A solved problem (top) and its neighbour (bottom); a donor drops from the top's best valley to the bottom."""
    text(c, title, x0 + w / 2, y0 - 40, 'serif', 44, PAPER, alpha=a, align='center')
    xs = np.linspace(0, 1, 400); X = lambda u: x0 + u * w
    for j, (cen, yy) in enumerate(((0.62, y0 + 90), (centre_b, y0 + 330))):
        z = curve(xs, cen); pts = np.c_[X(xs), yy - z * 80]
        c.drawPath(path_of(pts), pen(PAPER, 3.5, a))
        dz = z < -0.6
        if dz.any(): c.drawPath(path_of(pts[dz]), pen(SIGNAL, 6, a))
        text(c, ('Solved problem', 'Neighbour')[j], x0 - 10, yy - 70, 'sans', 28, STONE, alpha=a)
    u = 0.62; ya = y0 + 90 - curve(np.array(u), 0.62) * 80 - 12; yb = y0 + 330 - curve(np.array(u), centre_b) * 80 - 12
    ky = inout_cubic(k); by = lerp(ya, float(yb), ky)
    dp = pen(STONE, 2.5, a * 0.8); dp.setPathEffect(skia.DashPathEffect.Make([6, 8], 0))
    c.drawLine(X(u), float(ya) + 16, X(u), float(by) - 10, dp)
    c.drawCircle(X(u), float(by), 12, skia.Paint(AntiAlias=True, Color=argb(OURS, a)))

def b_twist(c, lt, dur, T0):
    heads(c, lt, T0, [('x1', 'Same spot on the dial, different answer'), ('x2', 'What matters: shared structure'),
                      ('x3', 'Ruggedness: does the start matter?')])
    t2 = S.local('x2', T0); fa = 1 - ph(lt, t2 - 0.3, 0.5)
    if fa > 0:
        hl = ph(lt, 0.3, 0.6)
        table(c, 99, T0, [-9] * 6, [fa * (1 - 0.75 * hl if i not in (1, 2) else 1) for i in range(6)])
        a = fa * ph(lt, S.word_t('x1', T0, 'donors helped'), 0.5)
        if a > 0:
            y1, y2 = Y0 + DY - 34, Y0 + 2 * DY + 30
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(1580, y1, 1890, y2), 16, 16), pen(SIGNAL, 3, a))
    b = ph(lt, t2, 0.6)
    if b > 0:
        k = ph(lt, S.word_t('x2', T0, 'whether a good') - 0.3, 1.6)
        panel(c, 220, 330, 620, 'Shared structure', 0.6, k, b)
        panel(c, 1080, 330, 620, 'No shared structure', 0.2, k, b)
    a3 = ph(lt, S.local('x3', T0) + 1.6, 0.6)
    if a3 > 0: text(c, 'Shared structure: can someone hand you a good one?', W / 2, 225, 'sans', 40, OURS, alpha=a3, align='center')
