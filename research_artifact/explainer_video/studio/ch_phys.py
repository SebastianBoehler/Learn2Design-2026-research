"""Acts I-II (v2): cold open, LIGO, the challenge, interference, shot noise, radiation pressure, cavities, squeezing.
Physics drawings are STANDARD/SCHEMATIC (shapes, not to scale); numbers spoken here are sourced in RESEARCH.md."""
import math
import numpy as np
from core import *
import data as D
from base import *
from parts import glyph, layout_cells, heavy, sticker, arrow, GOLD, SEMI

STAGE = (820, 180, 1820, 800)

def cur_k(t, cid, d=0.6, off=0.0): return out_cubic(ph(t, S(cid) + off, d))

def interferometer(c, x0, y0, sc=1.0, a=1.0, k=1.0):
    bs = x0 + 220 * sc
    rect(c, x0 - 40 * sc, y0 - 18 * sc, 70 * sc, 36 * sc, PAPER, a=a, sw=2)
    line(c, x0 + 30 * sc, y0, x0 + 520 * sc, y0, PAPER, 2, a, dash=(10, 8), upto=k)
    line(c, bs, y0, bs, y0 - 330 * sc, PAPER, 2, a, dash=(10, 8), upto=k)
    line(c, bs - 22 * sc, y0 + 22 * sc, bs + 22 * sc, y0 - 22 * sc, PAPER, 3, a)
    line(c, x0 + 520 * sc, y0 - 40 * sc, x0 + 520 * sc, y0 + 40 * sc, PAPER, 5, a * k)
    line(c, bs - 40 * sc, y0 - 330 * sc, bs + 40 * sc, y0 - 330 * sc, PAPER, 5, a * k)
    line(c, bs, y0, bs, y0 + 130 * sc, PAPER, 2, a * k, dash=(10, 8))
    circle(c, bs, y0 + 150 * sc, 20 * sc, PAPER, a=a * k, w=2)

# ======================================================================== 0 · cold open
def cold(c, t):
    a = 1 - inout_cubic(ph(t, E('o3') - 0.2, 0.4)) * 0
    out = inout_cubic(ph(t, S('o3') - 0.1, 0.5))
    for i, (w_, col) in enumerate((('200 knobs.', PAPER), ('4 hours.', PAPER), ('0 hints.', SIGNAL))):
        k = ph(t, S('o1') + 0.15 + i * 0.55, 0.45)
        if k <= 0: continue
        sc = lerp(1.35, 1.0, out_expo(k))
        heavy(c, w_, MX - out * 900, 380 + i * 170, 156, col, rot=-1.5 + i * 0.8, a=min(1, k * 3) * (1 - out), scale=sc)
    ku = out_cubic(ph(t, S('o1') + 1.6, 0.5))
    poly(c, [(MX, 735), (MX + 200, 742), (MX + 420, 731), (MX + 560, 740)], SIGNAL, 6, 1 - out, upto=ku)
    interferometer(c, 1150 + out * 700, 640, 1.05, a=1 - out, k=out_cubic(ph(t, S('o1') + 0.3, 1.6)))
    sticker(c, "it's mirrors all the way down", 1180 + out * 700, 300, rot=4, k=ph(t, S('o2') + 0.4, 0.6) * (1 - out))
    if t >= S('o2'):   # ripple rings behind everything: the thing we want to hear
        for j in range(5):
            r = ((t - S('o2')) * 160 + j * 140) % 700
            circle(c, 1380, 470, r, STONE, a=0.25 * (1 - r / 700) * (1 - out), w=1.2)
    if t >= S('o3') - 0.1:
        k = out_expo(ph(t, S('o3') + 0.2, 0.8))
        text(c, 'A lesson from zero', W / 2, 540 + (1 - k) * 30, 'serif', 140, PAPER, alpha=k, align='center')
        text(c, 'designing gravitational-wave detectors by search', W / 2, 610, 'sans', 30, STONE, alpha=out_cubic(ph(t, S('o3') + 0.8, 0.6)), align='center')

# ======================================================================== 1 · LIGO (after the v1 ripple cues)
def chirp(n=900):
    u = np.linspace(0, 1, n)
    tau = np.clip(1 - u, 1e-3, 1)
    f = 6 / tau ** 0.375
    phase = np.cumsum(f) / n * 2 * np.pi * 6
    amp = np.where(u < 0.93, tau ** -0.25, np.exp(-(u - 0.93) * 60) * 0.93 ** 0 * (0.07) ** -0.25)
    return u, amp / amp.max() * np.sin(phase)

def ligo(c, t):
    a = win(t, S('x1a') - 0.3, None)
    cur = cue_at(t)
    if t < S('x1b'):
        ka = a * win(t, S('x1a'), S('x1b') - 0.3)
        u, h = chirp()
        k = out_cubic(ph(t, S('x1a') + 0.2, 2.6))
        x0, x1, yc = 860, 1780, 470
        poly(c, np.c_[lerp(x0, x1, u), yc - h * 170], PAPER, 2.4, ka, upto=k)
        text(c, 'GW150914, 14 Sep 2015 · shape drawn, not data', x0, 720, 'sans', 20, STONE, alpha=ka * 0.8)
        text(c, 'two black holes → one', x1, 700, 'sans', 26, STONE, alpha=ka * k, align='right')
        bignum(c, '1.3 billion', MX, 560, t, S('x1a') + 1.0, S('x1b') - 0.3, size=90)
        sub(c, 'light-years away', MX, 610, t, S('x1a') + 1.2, S('x1b') - 0.3, size=30)
    elif t < S('x1c'):
        kb = a * win(t, S('x1b'), S('x1c') - 0.3)
        rows = [('one arm', '4 km'), ('a hair', '0.0001 m'), ('an atom', '0.0000000001 m'), ('a proton', '0.000000000000001 m'),
                ('the stretch', '0.000000000000000004 m')]
        for i, (nm, v) in enumerate(rows):
            k = out_cubic(ph(t, S('x1b') + 0.2 + i * 0.55, 0.5))
            y = 290 + i * 100
            last = i == len(rows) - 1
            text(c, nm, 900, y + (1 - k) * 12, 'sans', 30, SIGNAL if last else PAPER, alpha=kb * k)
            text(c, v, 1150, y + (1 - k) * 12, 'mono', 30, SIGNAL if last else STONE, alpha=kb * k, tracking=1)
            if i: line(c, 880, y - 70, 880, y - 30, HAIR, 1.4, kb * k)
        sticker(c, 'the most expensive ruler ever built', 980, 830, rot=-3, k=ph(t, S('x1b') + 3.4, 0.6) * kb)
    else:
        kc = a * win(t, S('x1c'), None)
        rng = np.random.default_rng(90)
        n = int(count(t, S('x1c') + 0.2, 2.0, 90))
        pts = rng.uniform([0, 0], [1, 1], (90, 2))
        for i in range(n):
            circle(c, lerp(880, 1300, pts[i, 0]), lerp(260, 640, pts[i, 1]), 5, PAPER, a=kc * 0.85)
        text(c, '~90 events by 2021 · GWTC-3', 880, 690, 'mono', 18, STONE, alpha=kc, tracking=1)
        kr = out_cubic(ph(t, S('x1c') + 2.4, 1.4))
        cx, cy = 1610, 420
        circle(c, cx, cy, 90, STONE, a=kc, w=1.6)
        circle(c, cx, cy, 90 + 90 * kr, OURS, a=kc * kr, w=2.4)
        circle(c, cx, cy, 6, PAPER, a=kc)
        text(c, 'half the noise → 2× the range', cx, cy + 250, 'sans', 24, OURS, alpha=kc * kr, align='center')
        text(c, '= 8× the volume heard', cx, cy + 284, 'sans', 24, OURS, alpha=kc * kr, align='center')
    heads = {'x1a': ['2015: LIGO', 'heard one.'], 'x1b': ['Smaller than', 'a proton.'], 'x1c': ['Quieter =', 'further.']}
    if cur in heads: cue_head(c, t, cur, heads[cur], size=60, hold_to=S('t1') if cur == 'x1c' else None)
    takeaway(c, t)

# ======================================================================== 2 · the challenge
def icon_code(c, x, y, a):
    text(c, '{ }', x, y + 18, 'mono', 64, PAPER, alpha=a, align='center')
def icon_sim(c, x, y, a):
    rect(c, x - 60, y - 40, 120, 80, PAPER, a=a, sw=2)
    u = np.linspace(-1, 1, 40); poly(c, np.c_[x + u * 48, y + np.sin(u * 6) * 16], PAPER, 2, a)
def icon_clock(c, x, y, a, k=1.0):
    circle(c, x, y, 46, PAPER, a=a, w=2.4)
    circle(c, x, y, 46, SIGNAL, a=a, w=4, upto=k)
    text(c, '4 h', x, y + 10, 'mono', 26, PAPER, alpha=a, align='center')

def challenge(c, t):
    a = win(t, S('x2a') - 0.3, None)
    cur = cue_at(t)
    if t < S('x2b'):
        ka = a * win(t, S('x2a'), S('x2b') - 0.3)
        headline(c, ['Can an algorithm', 'invent an instrument?'], 900, 420, t, S('x2a') + 0.3, S('x2b') - 0.3, size=84)
        glyph(c, 1300, 650, 56, layout_cells(7, lasers=2), ka * out_cubic(ph(t, S('x2a') + 1.6, 0.6)))
    elif t < S('x2c'):
        kb = a * win(t, S('x2b'), S('x2c') - 0.3)
        text(c, 'a person at a whiteboard', 900, 300, 'sans', 34, STONE, alpha=kb)
        line(c, 895, 290, lerp(895, 1290, out_cubic(ph(t, S('x2b') + 0.8, 0.4))), 290, SIGNAL, 4, kb)
        for i, (fn, lab) in enumerate(((icon_code, 'an algorithm'), (icon_sim, 'a physics simulator'), (icon_clock, 'a deadline'))):
            k = out_cubic(ph(t, S('x2b') + 1.2 + i * 0.5, 0.5))
            x = 1000 + i * 300
            fn(c, x, 520, kb * k) if fn is not icon_clock else icon_clock(c, x, 520, kb * k, out_cubic(ph(t, S('x2b') + 2.4, 2.0)))
            text(c, lab, x, 640, 'sans', 26, PAPER, alpha=kb * k, align='center')
    elif t < S('x2d'):
        kc = a * win(t, S('x2c'), S('x2d') - 0.3)
        for i in range(10):
            k = out_cubic(ph(t, S('x2c') + 0.2 + i * 0.12, 0.5))
            q, r_ = divmod(i, 5)
            x = 920 + r_ * 180; y = 330 + q * 250
            glyph(c, x, y, 34, layout_cells(100 + i, lasers=2), kc * k)
            icon_clock(c, x, y + 130, kc * k * 0.9, out_cubic(ph(t, S('x2c') + 1.5, 2.5)))
        text(c, 'hidden until the run starts', 920, 820, 'mono', 18, STONE, alpha=kc, tracking=1)
    else:
        kd = a * win(t, S('x2d'), None)
        x0, x1, yz = 880, 1760, 520
        bw = (x1 - x0) / len(D.BOARD)
        k = out_cubic(ph(t, S('x2d') + 0.2, 1.2))
        for b in D.BOARD:
            v = max(min(b['loss'], 1.0), -1.0)
            y0, y1 = sorted((yz, yz - v * 220 * k))
            rect(c, x0 + (b['rank'] - 0.64) * bw, y0, bw * 0.72, max(y1 - y0, 1), SIGNAL if v < 0 else STONE, a=kd * (1 if v < 0 else 0.5))
        text(c, f'ROUND 3 · {len(D.BOARD)} TEAMS · LOWER IS BETTER', x0, 250, 'mono', 18, STONE, alpha=kd, tracking=2)
        sticker(c, 'bragging rights', 1380, 760, rot=-4, k=ph(t, S('x2d') + 1.4, 0.6) * kd)
    heads = {'x2a': ['A big', 'question.'], 'x2b': ['No humans', 'in the loop.'], 'x2c': ['Ten hidden', 'layouts.'], 'x2d': ['A monthly', 'leaderboard.']}
    if cur in heads and cur != 'x2a': cue_head(c, t, cur, heads[cur], size=60, hold_to=S('x2t') if cur == 'x2d' else None)
    takeaway(c, t)

# ======================================================================== 3 · waves that cancel (before the v1 interferometer)
def waves(c, t):
    if t >= S('x3c') - 0.4: return delay(c, t)
    a = win(t, S('x3a') - 0.3, S('b1') - 0.3)
    cur = cue_at(t)
    x0, x1 = 880, 1780
    u = np.linspace(0, 1, 400)
    drift = t * 1.6
    phi = math.pi * out_cubic(ph(t, S('x3b') + 1.6, 2.4)) if t >= S('x3b') else 0.0
    w1 = np.sin(2 * np.pi * 3 * u - drift)
    poly(c, np.c_[lerp(x0, x1, u), 290 - w1 * 70], OURS, 3, a * out_cubic(ph(t, S('x3a') + 0.2, 0.8)), upto=out_cubic(ph(t, S('x3a') + 0.2, 1.4)))
    if t < S('x3b'):
        text(c, 'crest', x0 + 0.083 * (x1 - x0), 200, 'mono', 18, STONE, alpha=a, align='center')
        text(c, 'trough', x0 + 0.25 * (x1 - x0), 395, 'mono', 18, STONE, alpha=a, align='center')
    if t >= S('x3b'):
        kb = out_cubic(ph(t, S('x3b'), 0.6))
        w2 = np.sin(2 * np.pi * 3 * u - drift + phi)
        poly(c, np.c_[lerp(x0, x1, u), 470 - w2 * 70], GOLD, 3, a * kb)
        text(c, '+', 840, 390, 'serif', 60, STONE, alpha=a * kb)
        line(c, x0, 560, x1, 560, HAIR, 1, a * kb)
        poly(c, np.c_[lerp(x0, x1, u), 680 - (w1 + w2) * 70], PAPER, 4, a * kb)
        text(c, '=', 840, 700, 'serif', 60, STONE, alpha=a * kb)
        bright = abs(math.cos(phi / 2))
        lab = 'in step: bright' if phi < 0.3 else 'half a wavelength apart: dark' if phi > 2.9 else 'shifting...'
        text(c, lab, x1, 800, 'sans', 30, PAPER if bright > 0.5 else SIGNAL, alpha=a * kb, align='right')
        cx, cy = MX + 120, 600          # phase dial: how far out of step
        circle(c, cx, cy, 70, HAIR, a=a * kb, w=2)
        arrow(c, cx, cy, cx + 70, cy, OURS, 3, a * kb)
        arrow(c, cx, cy, cx + 70 * math.cos(phi), cy - 70 * math.sin(phi), GOLD, 3, a * kb)
        text(c, 'out of step by', cx + 110, cy - 10, 'sans', 22, STONE, alpha=a * kb)
        text(c, f'{phi / (2 * math.pi):.2f} wavelength', cx + 110, cy + 22, 'mono', 22, PAPER, alpha=a * kb)
    heads = {'x3a': ['Light is', 'a wave.'], 'x3b': ['Waves add.', 'Or cancel.']}
    if cur in heads: cue_head(c, t, cur, heads[cur], size=60)

def delay(c, t):
    """x3c: a stretched arm returns its light a little late -> two waves slightly out of step -> a little light."""
    a = win(t, S('x3c') - 0.3, None)
    x0, x1 = 880, 1780
    u = np.linspace(0, 1, 400); drift = t * 1.6
    phi = math.pi * 0.22 * out_cubic(ph(t, S('x3c') + 1.2, 2.2))
    w1 = np.sin(2 * np.pi * 3 * u - drift); w2 = -np.sin(2 * np.pi * 3 * u - drift + phi)
    poly(c, np.c_[lerp(x0, x1, u), 290 - w1 * 70], OURS, 3, a)
    poly(c, np.c_[lerp(x0, x1, u), 470 - w2 * 70], GOLD, 3, a)
    text(c, 'short arm', x0 - 20, 296, 'sans', 24, OURS, alpha=a, align='right')
    text(c, 'stretched arm, late', x0 - 20, 476, 'sans', 24, GOLD, alpha=a, align='right')
    line(c, x0, 560, x1, 560, HAIR, 1, a)
    poly(c, np.c_[lerp(x0, x1, u), 680 - (w1 + w2) * 70], PAPER, 4, a)
    text(c, 'at the detector', x0 - 20, 686, 'sans', 24, PAPER, alpha=a, align='right')
    sticker(c, 'a tiny delay → a little light', 1220, 840, rot=-3, k=ph(t, S('x3c') + 3.4, 0.6) * a * (1 - out_cubic(ph(t, S('x3t') - 0.4, 0.3))))
    cue_head(c, t, 'x3c', ['Late by', 'a hair.'], size=60, hold_to=S('x3t'))
    takeaway(c, t)

# ======================================================================== 4 · light comes in grains
def grains(c, t):
    a = win(t, S('x4a') - 0.3, None)
    cur = cue_at(t)
    if t < S('x4c'):
        y_roof = 640; x0, x1 = 900, 1760
        line(c, x0, y_roof, x1, y_roof, PAPER, 3, a)
        text(c, 'DETECTOR', x0, y_roof + 40, 'mono', 18, STONE, alpha=a, tracking=2)
        rng = np.random.default_rng(int(t * 30))
        slot = int(t * 30)
        for j in range(26):            # photons in flight: deterministic per arrival slot
            r = np.random.default_rng(slot - j)
            for _ in range(int(r.poisson(1.2))):
                x = r.uniform(x0, x1); y = lerp(220, y_roof, j / 26)
                circle(c, x, y, 4, GOLD, a=a * 0.9)
        if t >= S('x4b'):
            kb = out_cubic(ph(t, S('x4b'), 0.6))
            bins = 24; now = int((t - S('x4b')) * 4)
            for b in range(bins):
                r = np.random.default_rng(10_000 + now - b)
                n = r.poisson(12)
                h = n * 9
                rect(c, MX + b * 24, 820 - h, 18, h, PAPER, a=a * kb * 0.85)
            line(c, MX, 820 - 12 * 9, MX + bins * 24, 820 - 12 * 9, SIGNAL, 2, a * kb, dash=(6, 6))
            text(c, 'photons per instant', MX, 850, 'mono', 18, STONE, alpha=a * kb, tracking=1)
            term(c, t, 'shot noise', 'the random jitter in a photon count', S('x4b') + 0.6, S('x4c') - 0.3, y=520)
    else:
        kc = a * win(t, S('x4c'), None)
        for i, n in enumerate((100, 1_000, 10_000)):
            k = out_cubic(ph(t, S('x4c') + 0.3 + i * 0.6, 0.6))
            x = 960 + i * 300; rel = 1 / math.sqrt(n)
            line(c, x - 80, 500, x + 80, 500, PAPER, 2, kc * k)
            hh = 1400 * rel
            rect(c, x - 60, 500 - hh, 120, 2 * hh, SIGNAL, a=kc * k * 0.35)
            line(c, x - 60, 500 - hh, x + 60, 500 - hh, SIGNAL, 2, kc * k)
            line(c, x - 60, 500 + hh, x + 60, 500 + hh, SIGNAL, 2, kc * k)
            text(c, f'{n:,} photons', x, 700, 'sans', 28, PAPER, alpha=kc * k, align='center')
            text(c, f'±{rel:.0%}', x, 745, 'mono', 26, SIGNAL, alpha=kc * k, align='center')
        sticker(c, '×100 light → ÷10 jitter', 1080, 300, rot=-3, k=ph(t, S('x4c') + 2.4, 0.6) * kc)
    heads = {'x4a': ['Light comes', 'in grains.'], 'x4b': ['Grains', 'jitter.'], 'x4c': ['More light,', 'less jitter.']}
    if cur in heads: cue_head(c, t, cur, heads[cur], size=60, hold_to=S('x4t') if cur == 'x4c' else None)
    takeaway(c, t)

# ======================================================================== 5 · light also pushes
def mirror_scene(c, t, a, rate, jitter_scale):
    mx, my = 1500, 470
    slot = int(t * 30)
    disp = 0.0
    for j in range(40):
        r = np.random.default_rng(777 + slot - j)
        hits = r.poisson(rate)
        disp += hits * math.exp(-j / 12) * jitter_scale * (1 if (slot - j) % 2 else -0.8)
        for _ in range(hits if j < 14 else 0):
            y = my + r.uniform(-90, 90)
            x = lerp(900, mx - 10, j / 14) if j < 14 else mx
            circle(c, x, y, 4, GOLD, a=a * 0.9)
    disp = max(-24, min(24, disp))
    poly(c, [(mx + 70 + disp, my - 40), (mx + 100, my - 20), (mx + 80 + disp * 0.5, my), (mx + 100, my + 20), (mx + 70 + disp, my + 40)], STONE, 2, a)
    rect(c, mx + disp, my - 110, 16, 220, PAPER, a=a)
    rect(c, mx + 120, my - 140, 10, 280, HAIR, a=a)
    return disp

def push(c, t):
    a = win(t, S('x5a') - 0.3, None)
    cur = cue_at(t)
    if t < S('x5c'):
        rate = 0.6 if t < S('x5b') else 2.6
        disp = mirror_scene(c, t, a, rate, 3.0)
        text(c, 'each bounce: a tiny kick', 1500, 650, 'sans', 26, STONE, alpha=a, align='center')
        if t >= S('x5b'):
            kb = out_cubic(ph(t, S('x5b'), 0.5))
            hist = []
            for j in range(120):
                tt = t - j / 30; slot = int(tt * 30); dd = 0.0
                for q in range(40):
                    r = np.random.default_rng(777 + slot - q)
                    dd += r.poisson(2.6) * math.exp(-q / 12) * 3.0 * (1 if (slot - q) % 2 else -0.8)
                hist.append(max(-24, min(24, dd)))
            poly(c, [(900 + j * 4.5, 800 - h * 3) for j, h in enumerate(hist[::-1])], PAPER, 1.8, a * kb)
            text(c, 'mirror position', 900, 870, 'mono', 18, STONE, alpha=a * kb, tracking=1)
            term(c, t, 'radiation pressure', 'light pushing on a mirror; more power, more push', S('x5b') + 0.6, S('x5c') - 0.3, y=520)
    else:
        kc = a * win(t, S('x5c'), None)
        x0, x1, y0, y1 = 920, 1720, 230, 760
        P = np.geomspace(0.01, 100, 120)
        def X(p): return lerp(x0, x1, (np.log10(p) + 2) / 4)
        def Y(n): return lerp(y1, y0, (np.log10(n) + 1.3) / 2.6)
        shot = 1 / np.sqrt(P); rp = np.sqrt(P) * 0.25; tot = np.sqrt(shot ** 2 + rp ** 2)
        line(c, x0, y1, x1, y1, STONE, 1.4, kc); line(c, x0, y0, x0, y1, STONE, 1.4, kc)
        text(c, 'LASER POWER →', x1, y1 + 40, 'mono', 18, STONE, alpha=kc, align='right', tracking=2)
        text(c, 'NOISE ↑', x0, y0 - 20, 'mono', 18, STONE, alpha=kc, tracking=2)
        k1 = out_cubic(ph(t, S('x5c') + 0.2, 1.0)); k2 = out_cubic(ph(t, S('x5c') + 1.2, 1.0)); k3 = out_cubic(ph(t, S('x5c') + 2.4, 1.2))
        poly(c, np.c_[X(P), Y(shot)], OURS, 3, kc, upto=k1)
        text(c, 'shot noise', X(0.02), Y(shot[3]) - 16, 'sans', 24, OURS, alpha=kc * k1)
        poly(c, np.c_[X(P), Y(rp)], GOLD, 3, kc, upto=k2)
        text(c, 'radiation pressure', X(40), Y(rp[-10]) + 40, 'sans', 24, GOLD, alpha=kc * k2, align='right')
        poly(c, np.c_[X(P), Y(tot)], PAPER, 4, kc, upto=k3)
        i0 = int(np.argmin(tot))
        circle(c, X(P[i0]), Y(tot[i0]), 9, SIGNAL, a=kc * k3)
        text(c, 'sweet spot', X(P[i0]) - 20, Y(tot[i0]) + 80, 'sans', 26, SIGNAL, alpha=kc * k3, align='right')
        sticker(c, "you can't have it all", 1290, 330, rot=3, k=ph(t, S('x5c') + 3.6, 0.6) * kc * (1 - win(t, S('x5d'), None)))
        if t >= S('x5d'):
            kd = out_cubic(ph(t, S('x5d') + 0.3, 0.8))
            xw = X(20)
            rect(c, xw, y0, (x1 - xw) * kd, y1 - y0, SIGNAL, a=kc * 0.10)
            for xx in np.arange(xw, xw + (x1 - xw) * kd, 16): line(c, xx, y1, min(xx + 120, x1), y1 - 120, SIGNAL, 1, kc * 0.35)
            line(c, xw, y0, xw, y1, SIGNAL, 3, kc * kd)
            text(c, 'challenge limit: 3.5 MW in any mirror', xw + 10, y0 - 16, 'sans', 24, SIGNAL, alpha=kc * kd, align='center')
    heads = {'x5a': ['Light also', 'pushes.'], 'x5b': ['More power,', 'more shaking.'], 'x5c': ['A trade-off.'], 'x5d': ['And a wall.']}
    if cur in heads: cue_head(c, t, cur, heads[cur], size=60, hold_to=S('x5t') if cur == 'x5d' else None)
    takeaway(c, t)

# ======================================================================== 6 · cavities
def cavity(c, t):
    a = win(t, S('x6a') - 0.3, None)
    cur = cue_at(t)
    if t < S('x6b'):
        xl, xr, yc = 960, 1680, 470
        rect(c, xl - 8, yc - 140, 16, 280, PAPER, a=a * 0.6); rect(c, xr - 8, yc - 140, 16, 280, PAPER, a=a)
        n = int(count(t, S('x6a') + 0.3, 3.2, 40)) + 1
        pts = [((xl if i % 2 == 0 else xr), yc - 120 + i * 6) for i in range(n + 1)]
        poly(c, pts, GOLD, 1.6, a * 0.9)
        text(c, f'round trips: {n // 2}', 1320, 720, 'mono', 26, PAPER, alpha=a, align='center')
        text(c, 'near-perfect mirrors (R > 0.99)', 1320, 770, 'sans', 24, STONE, alpha=a, align='center')
    else:
        kb = a * win(t, S('x6b'), None)
        tuned = t < S('x6c')
        # the swing: pushed in time it grows, out of time it stalls
        px, py, L = 1060, 260, 300
        T0 = S('x6b')
        amp = 0.15 + 0.5 * out_cubic(ph(t, T0 + 0.3, 3.5)) if tuned else 0.12 + 0.03 * math.sin(t * 2)
        ang = amp * math.sin(2 * math.pi * 0.7 * (t - T0))
        bx, by = px + L * math.sin(ang), py + L * math.cos(ang)
        line(c, px - 80, py, px + 80, py, STONE, 3, kb); line(c, px, py, bx, by, PAPER, 2.4, kb); circle(c, bx, by, 18, PAPER, a=kb)
        phase_ok = math.cos(2 * math.pi * 0.7 * (t - T0)) > 0.9
        if phase_ok if tuned else math.cos(2 * math.pi * 0.7 * (t - T0)) < -0.9:
            arrow(c, bx - 90, by, bx - 24, by, SIGNAL, 4, kb)
        text(c, 'push in time' if tuned else 'push out of time', px, 640, 'sans', 28, PAPER if tuned else SIGNAL, alpha=kb, align='center')
        # stored light vs tuning: a sharp resonance peak
        x0, x1, y0, y1 = 1300, 1780, 260, 620
        d = np.linspace(-1, 1, 300); Fp = 400
        P = 1 / (1 + Fp * np.sin(d * math.pi / 2) ** 2)
        line(c, x0, y1, x1, y1, STONE, 1.4, kb)
        poly(c, np.c_[lerp(x0, x1, (d + 1) / 2), y1 - P * (y1 - y0)], PAPER, 3, kb)
        dm = 0.0 if tuned else 0.18 * out_cubic(ph(t, S('x6c') + 0.4, 1.0))
        Pm = 1 / (1 + Fp * math.sin(dm * math.pi / 2) ** 2)
        circle(c, lerp(x0, x1, (dm + 1) / 2), y1 - Pm * (y1 - y0), 9, OURS, a=kb)
        text(c, 'stored light', x0, y0 - 16, 'mono', 18, STONE, alpha=kb, tracking=1)
        text(c, 'tuning →', x1, y1 + 36, 'mono', 18, STONE, alpha=kb, align='right', tracking=1)
        if not tuned: sticker(c, 'touchy.', 1600, 720, rot=-5, k=ph(t, S('x6c') + 1.6, 0.6) * kb)
    heads = {'x6a': ['Bounce it.', 'Hundreds of times.'], 'x6b': ['Timing is', 'everything.'], 'x6c': ['Miss the timing,', 'lose it all.']}
    if cur in heads: cue_head(c, t, cur, heads[cur], size=60, hold_to=S('x6t') if cur == 'x6c' else None)
    takeaway(c, t)

# ======================================================================== 7 · squeezed light
def squeeze(c, t):
    a = win(t, S('x7a') - 0.3, None)
    cur = cue_at(t)
    cx, cy = 1300, 480
    line(c, cx - 380, cy, cx + 380, cy, STONE, 1.4, a); line(c, cx, cy - 300, cx, cy + 300, STONE, 1.4, a)
    text(c, 'BRIGHTNESS', cx + 380, cy + 36, 'mono', 18, STONE, alpha=a, align='right', tracking=2)
    text(c, 'TIMING', cx - 14, cy - 280, 'mono', 18, STONE, alpha=a, tracking=2, align='right')
    r_db = 0.0; tilt = 0.0
    if t >= S('x7b'): r_db = 9.0 * out_cubic(ph(t, S('x7b') + 0.5, 1.6))
    if t >= S('x7d'):                     # radiation pressure couples brightness into timing: the blob tilts
        tilt = 32 * out_cubic(ph(t, S('x7d') + 1.5, 2.0)) * (1 - out_cubic(ph(t, S('x7c'), 1.2)))
        kd = win(t, S('x7d') + 0.3, S('x7c') - 0.2)
        mxx, myy = 1000, 640; wob = 10 * math.sin(t * 9)
        rect(c, mxx + wob, myy - 60, 14, 120, PAPER, a=a * kd)
        arrow(c, mxx - 120, myy, mxx - 10 + wob, myy, GOLD, 3, a * kd)
        text(c, 'light mirror, pushed', mxx + 7, myy + 100, 'sans', 24, STONE, alpha=a * kd, align='center')
    if t >= S('x7c'): r_db = 9.0 + 8.0 * out_cubic(ph(t, S('x7c') + 0.5, 1.6))
    ratio = 10 ** (r_db / 20)
    sx, sy = 140 / ratio ** 0.6, 140 * ratio ** 0.4           # quieter in brightness (what we measure), louder in timing
    c.save(); c.rotate(-tilt, cx, cy)
    rng = np.random.default_rng(7)
    pts = rng.normal(0, 1, (500, 2))
    for p in pts[np.hypot(pts[:, 0], pts[:, 1]) < 2.0]:
        circle(c, cx + p[0] * sx * 0.5, cy + p[1] * sy * 0.5, 2.2, GOLD, a=a * 0.55)
    path = [(cx + sx * math.cos(q), cy + sy * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 120)]
    poly(c, path, PAPER, 2.6, a)
    c.restore()
    if r_db > 0.5:
        arrow(c, cx - sx - 60, cy, cx - sx - 6, cy, OURS, 3, a); arrow(c, cx + sx + 60, cy, cx + sx + 6, cy, OURS, 3, a)
        text(c, 'quieter where we measure', cx - sx - 70, cy + 150, 'sans', 26, OURS, alpha=a, align='right')
        text(c, 'noisier where we don’t', cx + sx + 30, cy - sy * 0.7, 'sans', 26, STONE, alpha=a)
        text(c, f'{r_db:4.1f} dB squeezed', cx + 400, cy + 260, 'mono', 26, PAPER, alpha=a, align='right')
    if t >= S('x7c'):
        sticker(c, 'by our estimate', 1520, 820, rot=-3, size=26, k=ph(t, S('x7c') + 2.0, 0.6) * a)
    if cur == 'x7b': term(c, t, 'squeezed light', 'quantum noise moved out of the direction you measure', S('x7b') + 0.6, S('x7c') - 0.3, y=560)
    heads = {'x7a': ['Noise is', 'a fuzzy circle.'], 'x7b': ['Squeeze', 'the circle.'], 'x7d': ['Light pushes,', 'noise tilts.'],
             'x7c': ['The best designs', 'squeeze themselves.']}
    if cur in heads: cue_head(c, t, cur, heads[cur], size=60, hold_to=S('x7t') if cur == 'x7c' else None)
    takeaway(c, t)
