"""Edits built from the film's own frames: the 16:9 trailer and silent blog loops.
A shot is (cue, offset_s, dur_s, copy): it plays the film from S(cue)+offset with chrome and captions off,
under a slow push-in."""
import math
import skia
from core import *
from timeline import S, E, CUE
from film import frame, vignette

W, H = 1920, 1080
XF = 0.30                      # cross-dissolve between shots (s)

# ---------------------------------------------------------------- shot lists
TRAILER = [  # 16:9 ~60 s: the whole arc, in the film's own headlines
    ('a1', 0.4, 3.0, None), ('a2', 0.6, 2.6, None), ('b3', 0.5, 2.8, None), ('b5', 2.2, 2.8, None),
    ('c4', 0.6, 2.6, None), ('e3', 0.8, 3.4, None), ('e5', 0.6, 2.6, None), ('f3', 0.6, 2.8, None),
    ('g4', 0.4, 3.0, None), ('h3', 2.4, 3.0, None), ('i3', 0.6, 3.0, None),
    ('CARD', 0, 2.6, ('We stopped walking better.', 'We started deeper.')),
    ('k4', 1.2, 3.4, None), ('k5', 0.6, 3.2, None), ('l2', 0.6, 3.4, None), ('m1', 0.6, 3.0, None),
    ('k6', 0.6, 4.2, None), ('n2', 0.4, 3.6, None),
]
LOOPS = {   # blog: one concept each, silent, no captions (cue, offset, dur)
    '01-gravitational-wave': ('a2', 0.0, 7.0), '02-interferometer': ('b3', 0.0, 7.0),
    '03-noise-to-one-score': ('d2', 0.0, 12.0), '04-loss-landscape': ('e3', 0.0, 10.0),
    '05-walls': ('f2', 0.0, 10.0), '06-walking-downhill': ('g3', 0.0, 9.0),
    '07-methods-on-the-plateau': ('h3', 0.0, 12.0), '08-the-gap': ('i3', 0.0, 8.0),
    '09-library-transplant': ('k3', 0.0, 12.0), '10-quarter-turns': ('k5', 0.0, 7.0),
    '11-race-first-hour': ('l1', 0.0, 14.0), '12-lock-timing': ('l3', 0.0, 9.0),
    '13-few-donors-most-locks': ('m2', 0.0, 8.0), '14-leaderboard': ('n1', 0.0, 16.0),
}
OPEN, CLOSE = 3.2, 4.6

def timeline(shots, open_s=OPEN, close_s=CLOSE):
    out, t = [], open_s
    for s in shots:
        out.append((t, s)); t += s[2]
    return out, t + close_s

def src_time(shot, lt):
    cue, off, dur, _ = shot
    return S(cue) + off + lt

def film_image(shot, lt):
    return frame(src_time(shot, lt), chrome_on=False, captions_on=False)

def push(c, img, k, a=1.0, rect=(0, 0, W, H), src=(0, 0, W, H)):
    """Draw the src region of img into rect with a slow push-in (k 0..1 -> scale 1.00..1.045)."""
    x, y, w, h = rect
    sx, sy, sw, sh = src
    s = 1.0 + 0.045 * k
    iw, ih = sw / s, sh / s
    p = skia.Paint(Alphaf=a)
    c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    c.drawImageRect(img, skia.Rect.MakeXYWH(sx + (sw - iw) / 2, sy + (sh - ih) / 2, iw, ih), skia.Rect.MakeXYWH(x, y, w, h),
                    skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), p)
    c.restore()

def card(c, t, lines, t0, dur, cx=W / 2, y=H / 2, size=96):
    a = min(out_cubic(ph(t, t0, 0.4)), 1 - inout_cubic(ph(t, t0 + dur - 0.35, 0.35)))
    if a <= 0: return
    for i, s in enumerate(lines):
        k = out_expo(ph(t, t0 + 0.15 + i * 0.5, 0.6))
        text(c, s, cx, y + i * size * 1.15 + (1 - k) * 30, 'serif', size, PAPER if i == 0 else SIGNAL, alpha=a * k, align='center')

def shot_layer(c, t, tl, rect, src=(0, 0, W, H)):
    """Composite the active shot (and the outgoing one during a dissolve) into rect."""
    for i, (t0, shot) in enumerate(tl):
        dur = shot[2]
        if not (t0 - XF <= t < t0 + dur + XF): continue
        a = min(clamp((t - t0 + XF) / XF), clamp((t0 + dur + XF - t) / XF))
        if a <= 0: continue
        if shot[0] == 'CARD':
            continue
        lt = clamp(t - t0, -XF, dur + XF)
        push(c, film_image(shot, lt), clamp((t - t0) / dur), a, rect, src)

def active(tl, t):
    for t0, shot in tl:
        if t0 <= t < t0 + shot[2]: return t0, shot
    return None, None

# ---------------------------------------------------------------- 16:9 trailer
def trailer_frame(t):
    tl, total = timeline(TRAILER)
    surf = skia.Surface(W, H)
    with surf as c:
        c.clear(argb(INK)); vignette(c)
        shot_layer(c, t, tl, (0, 0, W, H))
        t0, shot = active(tl, t)
        if shot and shot[0] == 'CARD': card(c, t, shot[3], t0, shot[2])
        card(c, t, ['Can an algorithm design', 'a gravitational-wave detector?'], 0.2, OPEN - 0.2, size=78, y=500)
        end_card(c, t, total - CLOSE, total)
    return surf.makeImageSnapshot()

def end_card(c, t, t0, t1, cx=W / 2, y=440, scale=1.0):
    a = out_cubic(ph(t, t0, 0.6)) * (1 - inout_cubic(ph(t, t1 - 0.5, 0.5)))
    if a <= 0: return
    text(c, 'LEARN2DESIGN', cx, y, 'mono', 30 * scale, STONE, alpha=a, tracking=10 * scale, align='center')
    k = out_expo(ph(t, t0 + 0.3, 0.7))
    text(c, 'A lesson from zero', cx, y + 120 * scale + (1 - k) * 30, 'serif', 110 * scale, PAPER, alpha=a * k, align='center')
    k2 = out_cubic(ph(t, t0 + 1.0, 0.6))
    text(c, 'Designing gravitational-wave detectors by search  ·  NeurIPS 2026 challenge', cx, y + 200 * scale, 'sans', 30 * scale, STONE, alpha=a * k2, align='center')
    text(c, 'Full film · 12 min', cx, y + 260 * scale, 'mono', 26 * scale, SIGNAL, alpha=a * k2, tracking=2, align='center')

def trailer_total():
    return timeline(TRAILER)[1]

def loop_frame(name, lt):
    cue, off, dur = LOOPS[name]
    return frame(S(cue) + off + lt, chrome_on=False, captions_on=False)
