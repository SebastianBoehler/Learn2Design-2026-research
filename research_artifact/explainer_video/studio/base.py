"""Layout, chrome, cards (recap ladder, title+question), takeaway band, term tags, provenance badges."""
import math
from os import environ as _os_env
import numpy as np
import skia
from core import *
from timeline import CUE, CH_START, CH_END, CS, CE, TOTAL, S, E, chapter_at, cue_at, RECAP_W, TITLE_W, CH_CUES, KIND, ORDER, take_start, body_start
from narration import CHAPTERS, SHORT, ACTS

W, H = 1920, 1080
MX, TOP, BOT = 110, 74, 1080 - 56
LS = 21
NCH = len(CHAPTERS) - 1          # chapter 0 is the cold open
STEP_W = (W - 2 * MX) / NCH
# provenance badges ----------------------------------------------------------
BADGE = {
    'RULE': ('CHALLENGE RULE · README / dfbench docs', False),
    'STD': ('STANDARD PHYSICS · drawn, not to scale', False),
    'STDOPT': ('STANDARD OPTIMIZATION · general idea', False),
    'SCH': ('SCHEMATIC · illustrative shape', False),
    'SCHMAP': ('SCHEMATIC TERRAIN · made-up surface', False),
    'MAPSC': ('SCHEMATIC PATHS · MEASURED SCORES', True),
    'MEAS': ('MEASURED · r3diag retained runs @402217f3', True),
    'GRID': ('MEASURED · 154 local simulations, case 6 (184 knobs)', True),
    'FAM': ('MEASURED · local re-evaluation, case 6', True),
    'LINE': ('MEASURED · 15 local simulations, case 5 (201 knobs)', True),
    'OFF': ('MEASURED · official leaderboard', True),
    'REPO': ('MEASURED · repo campaign (start probe)', True),
    'LIB': ('MEASURED · LC16 donor library, Oct 14', True),
    'LADDER': ('MEASURED · official rounds + local 4 h re-runs (panels differ)', True),
    'R3LOCAL': ('MEASURED · official R3 + our local A100 re-run of the same 10 layouts', True),
    'LOCKS': ('MEASURED · 156 local 4 h runs, lock-time analysis', True),
    'ADM': ('MEASURED · 1,834 logged transplants, 131 runs', True),
    'P2': ('MEASURED · 22 paired fresh layouts, 4 h, local A100', True),
    'SYM': ('EXACT SYMMETRY · rotated layouts score identically', False),
    'EST': ('ESTIMATE · noise-budget model of the 3×3 grid', False),
}

_LATE = []   # badge / legend draw requests, flushed above the caption layer

def flush_late(c):
    for fn, args in _LATE: fn(c, *args)
    _LATE.clear()

SHOW_BADGES = _os_env.get('L2D_BADGES', '0') == '1'   # provenance badges: off in the published cut (BADGE table stays as the record)

def badge(c, key, a=1.0):
    if SHOW_BADGES and key and a > 0: _LATE.append((_badge, (key, a)))

def _badge(c, key, a=1.0):
    if not key or a <= 0: return
    lab, solid = BADGE[key]
    bs = LS * 0.80
    w = text_width(lab, 'mono', bs, bs * .06) + 24
    by = BOT - 34
    if solid:
        rect(c, MX, by, w, 32, PAPER, a=a)
        text(c, lab, MX + 12, by + 22, 'mono', bs, INK, alpha=a, tracking=bs * .06)
    else:
        rect(c, MX + .5, by + .5, w, 31, STONE, a=a, sw=1)
        text(c, lab, MX + 12, by + 22, 'mono', bs, STONE, alpha=a, tracking=bs * .06)

def in_recap(t):
    ch = chapter_at(t)
    return ch in RECAP_W and RECAP_W[ch][0] <= t < RECAP_W[ch][1]

def in_title(t):
    ch = chapter_at(t)
    a, b = TITLE_W[ch]
    return a <= t < b

NOCHROME = {'x15a'}   # full-bleed moments (the keynote reveal)

def chrome(c, t):
    ch = chapter_at(t)
    if ch == 0 or cue_at(t) in NOCHROME: return
    if in_recap(t) or in_title(t): return
    num, title = CHAPTERS[ch][0], CHAPTERS[ch][1]
    s = LS * 0.92
    x = MX
    x += text(c, num, x, TOP, 'mono', s, PAPER, tracking=s * .08)
    text(c, '   ' + title.upper(), x, TOP, 'mono', s, STONE, tracking=s * .08)
    segw, gap = (34, 6) if NCH <= 10 else (28, 5)
    x0 = W - MX - NCH * segw - (NCH - 1) * gap
    for j in range(1, NCH + 1):
        xx = x0 + (j - 1) * (segw + gap)
        rect(c, xx, TOP - 7, segw, 2, HAIR)
        if j < ch: rect(c, xx, TOP - 7, segw, 2, STONE)
        elif j == ch:
            f = clamp((t - CH_START[j]) / max(CH_END[j] - CH_START[j], 1e-3))
            rect(c, xx, TOP - 7, segw * f, 2, PAPER)
    text(c, ACTS.get(ch, ''), x0 - 28, TOP, 'mono', s, STONE, tracking=s * .08, align='right')

def question_tag(c, t):
    """Persistent small question under the chrome while the chapter body plays."""
    ch = chapter_at(t)
    if ch == 0 or in_recap(t) or in_title(t) or cue_at(t) in NOCHROME: return
    ts = take_start(ch) or CH_END[ch]
    a = min(out_cubic(ph(t, TITLE_W[ch][1], 0.5)), 1 - inout_cubic(ph(t, ts - 0.3, 0.3)))
    if a <= 0: return
    text(c, 'Q', MX, TOP + 52, 'mono', 18, PAPER, alpha=a, tracking=1)
    text(c, CHAPTERS[ch][2], MX + 30, TOP + 52, 'sans', 22, STONE, alpha=a)

# ---------------------------------------------------------------- recap ladder
def ladder(c, upto, t, t0, x0=MX, y_base=880, step_w=150, step_h=58, lit=None, a=1.0, size=19, anim=True):
    """Staircase of takeaways 1..upto. Newest step rises in."""
    for i in range(1, upto + 1):
        kk = 1.0 if not anim else out_expo(ph(t, t0 + (i - 1) * 0.06, 0.45))
        if i == upto and anim: kk = out_expo(ph(t, t0 + 0.35, 0.6))
        if kk <= 0: continue
        x = x0 + (i - 1) * step_w; y = y_base - i * step_h
        newest = (i == (lit or upto))
        col = PAPER if newest else STONE
        line(c, x, y + (1 - kk) * 30, x + step_w - 8, y + (1 - kk) * 30, col, 2.4 if newest else 1.4, a * kk)
        line(c, x, y + (1 - kk) * 30, x, y + step_h + (1 - kk) * 30, HAIR, 1.0, a * kk)
        text(c, f'{i:02d}', x, y - 14 + (1 - kk) * 30, 'mono', 15, col, alpha=a * kk, tracking=1)
        # label, wrapped to two short lines
        words = SHORT[i].split(' ')
        l1, l2 = [], []
        for w_ in words:
            (l1 if text_width(' '.join(l1 + [w_]), 'sans', size) < step_w - 10 and not l2 else l2).append(w_)
        text(c, ' '.join(l1), x + 2, y + 24 + (1 - kk) * 30, 'sans', size, col, alpha=a * kk)
        if l2: text(c, ' '.join(l2), x + 2, y + 24 + ts(size) * 1.12 + (1 - kk) * 30, 'sans', size, col, alpha=a * kk)

def recap_card(c, t):
    """Between chapters: the count so far and the last few takeaways, newest brightest."""
    ch = chapter_at(t)
    r0, r1 = RECAP_W[ch]
    done = [k for k in range(1, ch) if CHAPTERS[k][3]]
    label(c, ACTS.get(ch - 1, '') or 'SO FAR', MX, 230, t, r0 + 0.05, r1 - 0.3, size=LS, rgb=STONE)
    headline(c, ['You now know', f'{len(done)} of {NCH} ideas.'], MX, 340, t, r0 + 0.05, r1 - 0.35, size=64)
    show = done[-4:]
    for i, k in enumerate(show):
        newest = k == done[-1]
        kk = out_expo(ph(t, r0 + 0.15 + i * 0.07, 0.45)) * (1 - inout_cubic(ph(t, r1 - 0.35, 0.35)))
        y = 560 + i * 92
        text(c, CHAPTERS[k][0], MX, y + (1 - kk) * 20, 'mono', 20, PAPER if newest else STONE, alpha=kk, tracking=2)
        text(c, CHAPTERS[k][3], MX + 70, y + (1 - kk) * 20, 'serif', 46 if newest else 36, PAPER if newest else STONE, alpha=kk * (1 if newest else 0.7))

def title_card(c, t):
    ch = chapter_at(t)
    t0, t1 = TITLE_W[ch]
    lt = t - t0; dur = t1 - t0
    num, title, q = CHAPTERS[ch][0], CHAPTERS[ch][1], CHAPTERS[ch][2]
    ko = inout_cubic(ph(t, t1 - 0.35, 0.35))
    poly(c, [(MX, 300), (W - MX, 300)], HAIR, 1, 1 - ko, upto=out_cubic(ph(lt, 0, 0.6)))
    poly(c, [(MX, 800), (W - MX, 800)], HAIR, 1, 1 - ko, upto=out_cubic(ph(lt, 0.1, 0.6)))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(MX - 10, 310, 760, 790))
    off = (1 - out_expo(ph(lt, 0, 0.5))) * 260 + ko * -260
    text(c, num, MX - 8, 700 + off, 'serif', 380, PAPER)
    c.restore()
    label(c, ACTS.get(ch, ''), 800, 350, t, t0 + 0.1, t1 - 0.3, size=LS, rgb=STONE)
    label(c, f'CHAPTER {num} / {NCH}', 800, 400, t, t0 + 0.15, t1 - 0.3, size=LS, rgb=STONE)
    headline(c, [title], 800, 500, t, t0 + 0.2, t1 - 0.35, size=88)
    # the question (spoken)
    qs = [cid for cid in CH_CUES[ch] if KIND[cid] == 'q'][0]
    lines = wrap(q, 'serif', 50, W - MX - 800)
    headline(c, lines, 800, 610, t, S(qs) - 0.1, t1 - 0.35, size=50, rgb=STONE, family='serif')

def wrap(s, family, size, maxw):
    out, cur = [], []
    for w_ in s.split(' '):
        if cur and text_width(' '.join(cur + [w_]), family, size) > maxw:
            out.append(' '.join(cur)); cur = [w_]
        else: cur.append(w_)
    if cur: out.append(' '.join(cur))
    return out

# ---------------------------------------------------------------- takeaway band
def takeaway(c, t, ch=None):
    ch = chapter_at(t)          # the band belongs to whichever chapter is playing
    ts = take_start(ch); te = CH_END[ch]
    if ts is None: return 0.0
    if t < ts - 0.2: return 0.0
    k = out_cubic(ph(t, ts - 0.2, 0.5)); ko = inout_cubic(ph(t, te - 0.4, 0.4))
    a = k * (1 - ko)
    if a <= 0: return 0.0
    y0 = 760
    rect(c, 0, y0 - 40, W, 300, INK, a=0.88 * a)
    line(c, MX, y0, MX + (W - 2 * MX) * out_cubic(ph(t, ts - 0.1, 0.7)), y0, PAPER, 1.4, a)
    label(c, f'TAKEAWAY {CHAPTERS[ch][0]}', MX, y0 + 44, t, ts, te - 0.3, size=LS, rgb=PAPER)
    lines = wrap(CHAPTERS[ch][3], 'serif', 66, W - 2 * MX - 300)
    headline(c, lines, MX, y0 + 124, t, ts + 0.05, te - 0.4, size=66)
    return a

# ---------------------------------------------------------------- term tag
def term(c, t, word, definition, tin, tout, x=MX, y=None):
    y = y if y is not None else 690
    k = out_cubic(ph(t, tin, 0.4))
    if tout is not None: k = min(k, 1 - inout_cubic(ph(t, tout, 0.3)))
    if k <= 0: return
    w1 = text_width(word.upper(), 'mono', 17, 1.2) + 22
    rect(c, x, y - 22 + (1 - k) * 8, w1, 32, PAPER, a=k)
    text(c, word.upper(), x + 11, y + (1 - k) * 8, 'mono', 17, INK, alpha=k, tracking=1.2)
    lines = wrap(definition, 'sans', 24, 560)
    for i, l in enumerate(lines):
        text(c, l, x + w1 + 16 if i == 0 else x, y + 2 + i * 32 + (1 - k) * 8 + (0 if i == 0 else 4), 'sans', 24, PAPER, alpha=k * 0.92)

# ---------------------------------------------------------------- text helpers
def sub(c, s, x, y, t, tin, tout=None, size=30, rgb=STONE, align='left', family='sans'):
    k = out_cubic(ph(t, tin, 0.45))
    if k <= 0: return
    if tout is not None:
        ko = ph(t, tout, 0.25)
        if ko >= 1: return
        k = min(k, 1 - ko)
    text(c, s, x, y + (1 - k) * 14, family, size, rgb, alpha=k, align=align)

def bignum(c, s, x, y, t, tin, tout=None, size=120, rgb=PAPER, align='left'):
    k = out_expo(ph(t, tin, 0.5))
    if k <= 0: return
    if tout is not None:
        ko = ph(t, tout, 0.25)
        if ko >= 1: return
        k = min(k, 1 - ko)
    text(c, s, x, y + (1 - k) * 30, 'monol', size, rgb, alpha=k, align=align)

def win(t, tin, tout, fin=0.35, fout=0.35):
    a = out_cubic(ph(t, tin, fin))
    if tout is not None: a = min(a, 1 - inout_cubic(ph(t, tout, fout)))
    return a

def cue_head(c, t, cid, lines, size=60, y=330, x=MX, hold_to=None):
    """Headline for a cue: rises in at cue start, leaves at the next cue start (or hold_to)."""
    i = ORDER.index(cid)
    nxt = S(ORDER[i + 1]) if i + 1 < len(ORDER) else TOTAL
    tout = (hold_to if hold_to is not None else nxt) - 0.3
    headline(c, lines, x, y, t, S(cid) - 0.05, tout, size=size)

def legend(c, a=1.0, lab='ORANGE = BETTER THAN VOYAGER (LOSS < 0)'):
    if a > 0: _LATE.append((_legend, (a, lab)))

def _legend(c, a=1.0, lab='ORANGE = BETTER THAN VOYAGER (LOSS < 0)'):
    """colour-rule legend, bottom right."""
    if a <= 0: return
    bs = LS * 0.78
    w = text_width(lab, 'mono', bs, bs * .06)
    x = W - MX - w; y = BOT - 34 + 22
    rect(c, x - 26, y - 13, 14, 14, SIGNAL, a=a)
    text(c, lab, x, y, 'mono', bs, STONE, alpha=a, tracking=bs * .06)

# ---------------------------------------------------------------- captions (silent cut: the narration is read, not heard)
import os as _os
CAPTIONS = _os.environ.get('L2D_CAPTIONS', '1') != '0'
_GRAD = None

def _grad():
    global _GRAD
    if _GRAD is None:
        p = skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [skia.Point(0, H - 250), skia.Point(0, H - 90)], [argb(INK, 0.0), argb(INK, 0.86)]))
        _GRAD = p
    return _GRAD

def caption(c, t):
    """Narration text of the current content cue, bottom centre. Title cards and takeaways carry their own text."""
    if not CAPTIONS or in_recap(t) or in_title(t): return
    from narration import CUES as _C
    cid = cue_at(t)
    if cid is None or KIND[cid] != 'c': return
    s, e = S(cid), E(cid)
    i = ORDER.index(cid)
    nxt = S(ORDER[i + 1]) if i + 1 < len(ORDER) else TOTAL
    a = min(out_cubic(ph(t, s - 0.05, 0.3)), 1 - inout_cubic(ph(t, nxt - 0.28, 0.25)))
    if a <= 0: return
    txt = [x[2] for x in _C if x[0] == cid][0]
    lines = wrap(txt, 'sans', 27, 1180)
    c.save(); p = _grad(); p.setAlphaf(a); c.drawRect(skia.Rect.MakeLTRB(0, H - 250, W, H), p); c.restore()
    y_last = H - 118
    for k, l in enumerate(lines):
        y = y_last - (len(lines) - 1 - k) * 37
        text(c, l, W / 2, y + (1 - a) * 6, 'sans', 27, PAPER, alpha=a * 0.94, align='center')
