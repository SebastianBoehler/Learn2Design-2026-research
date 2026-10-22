"""Approach explainer, beats 1b-1e: how a detector works. Interference, the power trade-off and the challenge's power
caps, cavities, squeezing. Ported from the lesson film's scenes (ch_phys: delay, push, cavity, squeeze) into look A.
Drawings are schematic; spoken numbers are sourced in APPROACH_OUTLINE.md. SIGNAL marks only the deepest designs."""
import math
import numpy as np
import skia
from core import text, mix, lerp, clamp, ph, out_cubic, out_expo, inout_cubic, poly, line, circle, rect, \
    PAPER, STONE, HAIR, SIGNAL, OURS
from parts import arrow
import ap_script as S
import ap_beats1 as B1

W, H = 1920, 1080
INK2 = mix(PAPER, STONE, 0.5)                                   # the second arm / secondary curves: a softer ink

def word_t(cid, T0, w):
    """Beat-local time at which word `w` of cue `cid` is spoken (by character share of the line)."""
    if cid not in S.CUE_T: return 99.0
    t0, dur, ln = S.CUE_T[cid]; i = ln.lower().find(w.lower())
    return t0 - T0 + dur * max(i, 0) / len(ln)

def heads(c, lt, T0, items, y=170, size=76):
    """One headline per cue, replaced at the next cue."""
    ts = [S.local(cid, T0) for cid, _ in items] + [1e9]
    for i, (cid, s) in enumerate(items):
        k = out_expo(ph(lt, ts[i], 0.5)); a = k * (1 - ph(lt, ts[i + 1] - 0.35, 0.3))
        if a > 0: text(c, s, W / 2, y + (1 - k) * 28, 'serif', size, PAPER, alpha=a, align='center')

def note(c, s, a, x=W / 2, y=905):
    text(c, s, x, y, 'sans', 26, STONE, alpha=a, align='center')

# ---------------------------------------------------------------- interference: a stretched arm leaks light
def pulses(c, u, leak):
    """Light pulses along the glyph's beams (glyph coordinates): in, out along both arms, back, and (leak) to the PD."""
    (lx, ly), (bx, by), (ex, _), (_, ey), (_, py) = B1.LASER, B1.BS, B1.EX, B1.EY, B1.PD
    if u < 0.3: circle(c, lerp(lx + 20, bx, u / 0.3), by, 11, PAPER); return
    if u < 0.85:
        v = (u - 0.3) / 0.55; d = 1 - abs(1 - 2 * v)
        circle(c, lerp(bx, ex, d), by, 11, PAPER); circle(c, bx, lerp(by, ey, d), 11, PAPER); return
    if leak > 0.05: circle(c, bx, lerp(by, py - 30, (u - 0.85) / 0.15), 9, OURS, a=leak)

def b_interfere(c, lt, dur, T0):
    d1, d2 = S.local('d1', T0), S.local('d2', T0)
    k = inout_cubic(ph(lt, 0.1, 1.0))                                   # beat-1 glyph slides left and shrinks
    st = out_cubic(ph(lt, word_t('d2', T0, 'stretch'), 1.6))           # how far the arm is stretched (0..1)
    s = lerp(1, 0.7, k)
    c.save(); c.translate(lerp(0, -176, k), lerp(0, 125, k)); c.scale(s, s)
    B1.detector(c, lt, 1.0, 1 + 0.035 * st, 1.0)
    if lt > d1 + 0.6: pulses(c, ((lt - d1 - 0.6) / 2.2) % 1.0, st)
    for j in range(3):                                                  # the leak: rings around the photodetector
        r = 34 + (lt * 40 + j * 22) % 66
        circle(c, B1.PD[0], B1.PD[1], r, OURS, a=st * (1 - (r - 34) / 66), w=5)
    text(c, 'Laser', B1.LASER[0] - 35, B1.LASER[1] + 80, 'sans', 40, STONE, alpha=k, align='center')
    text(c, 'Photodetector', B1.PD[0] + 60, B1.PD[1] + 16, 'sans', 40, STONE, alpha=k)
    c.restore()
    a = out_cubic(ph(lt, d2 - 0.3, 0.6))                                # right: the two returns and their sum
    if a > 0:
        x0, x1 = 1120, 1800; u = np.linspace(0, 1, 400); drift = lt * 1.6; phi = math.pi * 0.3 * st
        w1 = np.sin(2 * np.pi * 3 * u - drift); w2 = -np.sin(2 * np.pi * 3 * u - drift + phi)
        for y, wv, rgb, lab, wd in ((330, w1, OURS, 'arm 1', 3), (490, w2, INK2, 'arm 2', 3), (700, w1 + w2, PAPER, 'output', 4)):
            poly(c, np.c_[lerp(x0, x1, u), y - wv * 60], rgb, wd, a)
            text(c, lab, x0 - 24, y + 10, 'sans', 30, rgb, alpha=a, align='right')
        line(c, x0, 590, x1, 590, HAIR, 2, a)
        dark = 1 - out_cubic(clamp(st * 3))
        text(c, 'dark: the two cancel', (x0 + x1) / 2, 820, 'sans', 34, STONE, alpha=a * dark, align='center')
        text(c, 'out of step: a little light', (x0 + x1) / 2, 820, 'sans', 34, OURS, alpha=a * (1 - dark), align='center')
    heads(c, lt, T0, [('d1', 'Split, send, recombine'), ('d2', 'A stretched arm leaks light')])

# ---------------------------------------------------------------- power: grains vs pushes, and the challenge's caps
PX0, PX1, PY0, PY1 = 470, 1440, 300, 800
PWALL = 1.0                                                             # cap left of the sweet spot (P = 4)
def X(p): return lerp(PX0, PX1, (np.log10(p) + 2) / 4)
def Y(n): return lerp(PY1, PY0, (np.log10(n) + 1.2) / 2.5)
def shot(p): return 1 / np.sqrt(p)
def push(p): return 0.25 * np.sqrt(p)
def tot(p): return np.sqrt(shot(p) ** 2 + push(p) ** 2)

def grains(c, lt, a, rate, mirror):
    """Mini panel: grains of light flying right; on a detector line (count jitter) or on a mirror (it shakes)."""
    x0, x1, yc, slot, disp = 1530, 1800, 470, int(lt * 30), 0.0
    for j in range(20):
        r = np.random.default_rng(900 + slot - j); n = int(r.poisson(rate))
        disp += n * math.exp(-j / 8) * (1 if (slot - j) % 2 else -0.85)
        for _ in range(n): circle(c, lerp(x0, x1 - 12, j / 20), yc + r.uniform(-80, 80), 4.5, INK2, a=a * 0.9)
    disp = clamp(disp * 2.2 * mirror, -22, 22)
    rect(c, x1 + disp, yc - 100, 14 if mirror else 6, 200, PAPER, a=a)
    return disp

def b_power(c, lt, dur, T0):
    w1, w2, w3 = (S.local(k, T0) for k in ('w1', 'w2', 'w3'))
    a = out_cubic(ph(lt, 0.0, 0.5))
    line(c, PX0, PY1, PX1, PY1, STONE, 2, a); line(c, PX0, PY0, PX0, PY1, STONE, 2, a)
    text(c, 'Laser power', PX1, PY1 + 48, 'sans', 32, STONE, alpha=a, align='right')
    text(c, 'Noise', PX0 - 16, PY0 - 22, 'sans', 32, STONE, alpha=a)
    P = np.geomspace(0.01, 100, 160)
    kw = out_cubic(ph(lt, w3 + 0.3, 1.0))                               # the cap slides in from the right
    k1 = out_cubic(ph(lt, w1 + 0.3, 1.2)); k2 = out_cubic(ph(lt, w2 + 0.2, 1.2)); k3 = out_cubic(ph(lt, w2 + 1.6, 1.2))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(PX0, PY0 - 40, PX1, PY1))
    poly(c, np.c_[X(P), Y(shot(P))], OURS, 4, a, upto=k1)
    text(c, 'grains jitter', X(0.012), Y(shot(0.012)) - 22, 'sans', 30, OURS, alpha=k1 * (1 - kw))
    poly(c, np.c_[X(P), Y(push(P))], INK2, 4, a, upto=k2, dash=(12, 10))
    text(c, 'light pushes', PX1 - 10, Y(tot(100)) - 24, 'sans', 30, INK2, alpha=k2, align='right')
    poly(c, np.c_[X(P), Y(tot(P))], PAPER, 5, a, upto=k3)
    c.restore()
    if kw > 0:
        xw = lerp(PX1, X(PWALL), kw)
        rect(c, xw, PY0 - 20, PX1 - xw, PY1 - PY0 + 20, STONE, a=0.12)
        for xx in np.arange(xw, PX1, 22): line(c, xx, PY1, min(xx + 90, PX1), PY1 - 90, STONE, 1.5, 0.35)
        line(c, xw, PY0 - 20, xw, PY1, PAPER, 4)
        text(c, 'cap', xw + 14, PY0 + 16, 'sans', 32, PAPER, alpha=kw)
    # the power knob and its design dot: up the shot curve, to the sweet spot, then back against the cap
    p = 10 ** lerp(-1.6, -0.4, ph(lt, w1 + 1.0, 2.5)); on = shot
    if lt > w2 + 1.6: p = 10 ** lerp(-0.4, math.log10(4), ph(lt, w2 + 2.2, 1.4)); on = tot
    if kw > 0: p = 10 ** lerp(math.log10(4), math.log10(PWALL) - 0.03, out_cubic(ph(lt, w3 + 0.6, 0.9))); on = tot
    deep = out_cubic(ph(lt, word_t('w3', T0, 'deepest'), 0.5))
    B1.dial(c, 250, 420, 46, -2.4 + 1.2 * (math.log10(p) + 2))
    text(c, 'Laser power', 250, 510, 'sans', 30, STONE, align='center')
    if lt > w1 + 0.8:
        dx, dy = X(p), Y(on(p)); circle(c, dx, dy, 14, mix(OURS, SIGNAL, deep))
        if 0.4 < ph(lt, w2 + 2.2, 1.4) and kw <= 0 and on is tot:
            text(c, 'sweet spot', dx, dy + 56, 'sans', 30, PAPER, alpha=out_cubic(ph(lt, w2 + 3.0, 0.5)), align='center')
        if deep > 0:
            arrow(c, dx - 150, dy - 110, dx - 22, dy - 18, SIGNAL, 3, deep)
            text(c, 'the deepest designs', dx - 160, dy - 126, 'sans', 32, SIGNAL, alpha=deep, align='right')
    # right: grains on a detector (w1), on a mirror (w2), then the three caps (w3)
    g = out_cubic(ph(lt, w1 + 0.2, 0.5)) * (1 - ph(lt, w3, 0.4))
    if g > 0:
        mirror = lt > w2
        grains(c, lt, g, 0.4 + 1.1 * (math.log10(p) + 2), 1.0 if mirror else 0.0)
        text(c, 'light pushes the mirror' if mirror else 'light arrives in grains', 1665, 620, 'sans', 30, STONE, alpha=g, align='center')
    for i, (big, small, w) in enumerate((('3.5 MW', 'on any mirror', 'three'), ('2 kW', 'through any glass', 'two kilo'),
                                         ('10 mW', 'at the detector', 'ten'))):
        kc = out_cubic(ph(lt, word_t('w3', T0, w) - 0.1, 0.5))
        if kc <= 0: continue
        y = 360 + i * 150; hot = deep * (i < 2)                         # the deepest designs sit at the first two
        text(c, big, 1540, y + (1 - kc) * 16, 'serif', 60, mix(PAPER, SIGNAL, hot), alpha=kc)
        text(c, small, 1540, y + 46, 'sans', 30, STONE, alpha=kc)
    heads(c, lt, T0, [('w1', 'More light, less jitter'), ('w2', 'More light, more shaking'), ('w3', 'And a power cap')])

# ---------------------------------------------------------------- cavities: light builds up between two mirrors
def resonance(d, F=400.0): return 1 / (1 + F * np.sin(d * math.pi / 2) ** 2)

def b_cavity(c, lt, dur, T0):
    v1, v2 = S.local('v1', T0), S.local('v2', T0)
    m = inout_cubic(ph(lt, v2 - 0.3, 0.8))                              # the cavity moves left to make room
    xl, xr, yc = lerp(600, 330, m), lerp(1420, 980, m), 540
    det = 0.2 * out_cubic(ph(lt, word_t('v2', T0, 'off by') + 0.2, 0.8))  # detuning: off the resonance
    build = ph(lt, v1 + 0.4, word_t('v1', T0, 'about') - v1) * resonance(det)
    a = out_cubic(ph(lt, 0.0, 0.5)); xr += 18 * det / 0.2
    rect(c, 120, yc - 30, 110, 60, PAPER, a=a)
    text(c, 'Laser', 175, yc + 90, 'sans', 32, STONE, alpha=a, align='center')
    line(c, 232, yc, xl, yc, OURS, 4, a)
    n = 2 + int(30 * clamp(build * 1.6))                                # round trips: the stored beam thickens
    pts = [(xl if i % 2 == 0 else xr, yc - 110 + 220 * i / n) for i in range(n + 1)]
    poly(c, pts, OURS, 1.5 + 5 * build, a * (0.35 + 0.65 * build))
    rect(c, xl - 9, yc - 140, 18, 280, PAPER, a=a); rect(c, xr - 9, yc - 140, 18, 280, PAPER, a=a)
    wv = 10 ** (2 + math.log10(35000) * clamp(build / max(resonance(0), 1e-6)))
    kin = out_cubic(ph(lt, word_t('v1', T0, 'about') - 0.1, 0.5))
    text(c, 'about 100 W in', 175, yc - 70, 'sans', 30, STONE, alpha=kin, align='center')
    label = f'{wv / 1e6:.1f} MW stored' if wv >= 1e6 else f'{wv / 1e3:.0f} kW stored' if wv >= 1e3 else f'{wv:.0f} W stored'
    text(c, label, (xl + xr) / 2, yc + 230, 'serif', 64, PAPER, alpha=a * clamp((lt - v1 - 0.4) * 2), align='center')
    k = out_cubic(ph(lt, v2 - 0.1, 0.6))                                # right: stored light vs tuning, a sharp peak
    if k > 0:
        x0, x1, y0, y1 = 1180, 1800, 330, 760; d = np.linspace(-1, 1, 400)
        line(c, x0, y1, x1, y1, STONE, 2, k)
        poly(c, np.c_[lerp(x0, x1, (d + 1) / 2), y1 - resonance(d) * (y1 - y0)], PAPER, 4, k)
        circle(c, lerp(x0, x1, (det + 1) / 2), y1 - resonance(det) * (y1 - y0), 14, OURS, a=k)
        text(c, 'Stored light', x0, y0 - 24, 'sans', 32, STONE, alpha=k)
        text(c, 'Mirror spacing', x1, y1 + 48, 'sans', 32, STONE, alpha=k, align='right')
        kh = out_cubic(ph(lt, word_t('v2', T0, 'off by') + 0.6, 0.5))
        text(c, 'off by a hair', lerp(x0, x1, 0.6) + 20, y1 - 60, 'sans', 32, OURS, alpha=kh * k)
    heads(c, lt, T0, [('v1', 'Store the light'), ('v2', 'Touchy')])

# ---------------------------------------------------------------- squeezing: a knob, but not where the depth comes from
def toggle(c, x, y, on, a):
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y - 24, 92, 48), 24, 24)
    c.drawRRect(r, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(int(255 * a), *mix(HAIR, OURS, on))))
    circle(c, x + lerp(24, 68, on), y, 19, mix(STONE, (255, 255, 255), 0.9), a=a)

def b_squeeze(c, lt, dur, T0):
    q1, q2, q3 = (S.local(k, T0) for k in ('q1', 'q2', 'q3'))
    m = inout_cubic(ph(lt, q2 - 0.3, 0.9))                              # the noise picture moves left, shrinks
    cx, cy, sc = lerp(960, 380, m), lerp(560, 540, m), lerp(1.0, 0.62, m)
    a = out_cubic(ph(lt, 0.0, 0.5)); off1 = out_cubic(ph(lt, word_t('q2', T0, 'switching') + 0.3, 0.5))
    sq = 10 * out_cubic(ph(lt, word_t('q1', T0, 'moved') - 0.2, 1.4)) * (1 - off1)   # switched off: back to a circle
    ratio = 10 ** (sq / 20); sx, sy = 170 * sc / ratio ** 0.6, 170 * sc * ratio ** 0.4
    line(c, cx - 300 * sc, cy, cx + 300 * sc, cy, STONE, 2, a); line(c, cx, cy - 280 * sc, cx, cy + 280 * sc, STONE, 2, a)
    text(c, 'measured', cx + 300 * sc, cy + 44, 'sans', 30, STONE, alpha=a * (1 - m), align='right')
    pts = np.random.default_rng(7).normal(0, 1, (520, 2)); pts = pts[np.hypot(*pts.T) < 2.0]
    for p in pts: circle(c, cx + p[0] * sx * 0.5, cy + p[1] * sy * 0.5, 2.6, OURS, a=a * 0.5)
    poly(c, [(cx + sx * math.cos(u), cy + sy * math.sin(u)) for u in np.linspace(0, 2 * math.pi, 140)], PAPER, 3.4, a)
    if sq > 0.5:
        ka = a * (1 - m)
        arrow(c, cx - sx - 70, cy, cx - sx - 8, cy, OURS, 3.5, ka); arrow(c, cx + sx + 70, cy, cx + sx + 8, cy, OURS, 3.5, ka)
        text(c, 'quieter where we measure', cx - sx - 80, cy - 24, 'sans', 32, OURS, alpha=ka, align='right')
        text(c, 'noisier where we don’t', cx + 40, cy - sy - 16, 'sans', 32, STONE, alpha=ka)
        text(c, f'{sq:4.1f} dB squeezed (the challenge allows up to 10)', 960, 860, 'sans', 30, STONE, alpha=ka, align='center')
    k = out_cubic(ph(lt, q2 - 0.1, 0.6))                                # right: two switches, measured in the deepest designs
    if k > 0:
        x0 = 760; circle(c, x0 + 12, 300, 11, SIGNAL, a=k)
        text(c, 'Measured in the deepest designs, in the challenge simulator', x0 + 36, 312, 'sans', 32, SIGNAL, alpha=k)
        off2 = out_cubic(ph(lt, word_t('q2', T0, 'freeze') + 0.3, 0.5))
        bx0, bx1 = 1220, 1800
        for i, (lab, off, res) in enumerate((('Squeezing off', off1, 'loss changes by at most 0.001'),
                                             ('Mirrors frozen', off2, 'signal drops 1,000× to 100,000×'))):
            y = 450 + i * 210; ki = k * (1 if i == 0 else out_cubic(ph(lt, word_t('q2', T0, 'freeze') - 0.2, 0.5)))
            if ki <= 0: continue
            toggle(c, x0, y, 1 - off, ki); text(c, lab, x0 + 116, y + 12, 'sans', 36, PAPER, alpha=ki)
            rect(c, bx0, y - 18, bx1 - bx0, 36, HAIR, a=ki * 0.5)       # the bar: full = before the switch
            frac = 1.0 if i == 0 else lerp(1.0, 0.004, off)
            rect(c, bx0, y - 18, (bx1 - bx0) * frac, 36, OURS, a=ki)
            text(c, res, bx0, y + 62, 'sans', 30, STONE, alpha=ki * off)
            text(c, 'loss' if i == 0 else 'detected signal', bx0, y - 32, 'sans', 28, STONE, alpha=ki)
        kq = out_cubic(ph(lt, q3 + 0.2, 0.6))
        text(c, 'Depth from mirror motion · mechanism not yet identified', 1280, 860, 'sans', 34, PAPER, alpha=kq, align='center')
    heads(c, lt, T0, [('q1', 'Squeezed light'), ('q2', 'Not the squeezing'), ('q3', 'The mirrors move')])
