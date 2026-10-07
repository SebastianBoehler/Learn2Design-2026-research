"""Shared layout, chrome, chapter cards, type helpers for the longform film."""
import math
import numpy as np
import skia
from core import *
import data as D
from timeline import CUE, CH_START, CH_END, TOTAL, S, E, chapter_at
from narration import CUES
ORDER = [c[0] for c in CUES]
from narration import CHAPTERS

W, H = 1920, 1080
MX, TOP, BOT = 110, 74, 1080 - 56
HS, BS, LS = 84, 34, 22          # headline / body / label sizes (desktop-legible)
DIM = (96, 93, 85)               # recessive text

# provenance badges -------------------------------------------------------
BADGE = {
    'RULE': ('CHALLENGE RULE · README / dfbench docs', False),
    'SCHEMATIC': ('SCHEMATIC · ILLUSTRATIVE', False),
    'STANDARD': ('STANDARD OPTIMIZATION · NOT REPO-SPECIFIC', False),
    'MEASURED': ('MEASURED · ' + D.PROV, True),
    'SIM': ('MEASURED · local re-evaluation, case 6, 184 params', True),
    'OFFICIAL': ('MEASURED · official leaderboard', True),
    'MAP': ('SCHEMATIC MAP · MEASURED SCORES', True),
    'SLICE': ('SCHEMATIC SURFACE · built like a real slice', False),
    'REPO': ('MEASURED · repo campaigns (geometry, r3diag, starts)', True),
    'HESS': ('MEASURED · Hessian probe, case 6', True),
}
# which badge is shown from each cue start (chapter cards hide the badge)
CUE_BADGE = {
 'a1': 'RULE', 'a2': 'SCHEMATIC', 'a3': 'RULE', 'a4': 'RULE',
 'b1': 'SCHEMATIC', 'b2': 'RULE', 'b3': 'MEASURED', 'b4': 'MEASURED', 'b5': 'MEASURED', 'b6': 'MEASURED', 'b7': 'RULE',
 'c1': 'RULE', 'c2': 'MEASURED', 'c3': 'MEASURED', 'c4': 'SLICE', 'c5': 'SLICE', 'c6': 'MEASURED',
 'd1': 'MEASURED', 'd2': 'SIM', 'd3': 'HESS', 'd4': 'STANDARD', 'd5': 'RULE', 'd6': 'MEASURED', 'd7': 'MEASURED',
 'e1': 'MAP', 'f2': 'MEASURED', 'f3': 'MEASURED', 'f4': 'REPO', 'f5': 'OFFICIAL', 'f6': 'OFFICIAL',
 'g1': 'MAP', 'g2': 'REPO', 'g3': 'OFFICIAL', 'g4': 'RULE', 'g5': 'RULE',
}
ORDER = [c for c in CUE]  # cue order

def badge_at(t):
    key = None
    for cid in ORDER:
        if t >= S(cid) - 0.15 and cid in CUE_BADGE: key = CUE_BADGE[cid]
    return key

def in_card(t):
    ch = chapter_at(t)
    first = [c for c in ORDER if CUE[c][2] == ch][0]
    return t < S(first) - 0.05 and ch > 1

def chrome(c, t):
    ch = chapter_at(t)
    num, title = CHAPTERS[ch]
    if t < 2.0: return
    if in_card(t): return
    k = 1.0
    x = MX
    s = LS * 0.95
    x += text(c, num, x, TOP, 'mono', s, PAPER, tracking=s * .08)
    text(c, '   ' + title.upper(), x, TOP, 'mono', s, STONE, tracking=s * .08)
    text(c, 'LEARN2DESIGN · HOW THE SEARCH WORKS', W - MX, TOP, 'mono', s, STONE, tracking=s * .08, align='right')
    # chapter progress: 7 segments
    n = 7; segw, gap = 46, 7
    x0 = W - MX - n * segw - (n - 1) * gap
    for j in range(1, n + 1):
        xx = x0 + (j - 1) * (segw + gap)
        rect(c, xx, BOT - 13, segw, 2, HAIR)
        if j < ch: rect(c, xx, BOT - 13, segw, 2, STONE)
        elif j == ch:
            f = clamp((t - CH_START[j]) / max(CH_END[j] - CH_START[j], 1e-3))
            rect(c, xx, BOT - 13, segw * f, 2, PAPER)
    # badge
    key = badge_at(t)
    if key:
        lab, solid = BADGE[key]
        bs = LS * 0.82
        w = text_width(lab, 'mono', bs, bs * .06) + 24
        by = BOT - 34
        if solid:
            rect(c, MX, by, w, 32, PAPER)
            text(c, lab, MX + 12, by + 22, 'mono', bs, INK, tracking=bs * .06)
        else:
            rect(c, MX + .5, by + .5, w, 31, STONE, sw=1)
            text(c, lab, MX + 12, by + 22, 'mono', bs, STONE, tracking=bs * .06)

# chapter cards ------------------------------------------------------------
def card(c, t, motif):
    ch = chapter_at(t)
    t0 = CH_START[ch]; lt = t - t0
    first = [cc for cc in ORDER if CUE[cc][2] == ch][0]
    dur = S(first) - t0
    num, title = CHAPTERS[ch]
    k_in = out_expo(ph(lt, 0.0, 0.5)); k_out = inout_cubic(ph(lt, dur - 0.35, 0.35))
    # hairline frame draws on
    poly(c, [(MX, 300), (W - MX, 300)], HAIR, 1, 1 - k_out, upto=out_cubic(ph(lt, 0, 0.6)))
    poly(c, [(MX, 800), (W - MX, 800)], HAIR, 1, 1 - k_out, upto=out_cubic(ph(lt, 0.1, 0.6)))
    # numeral, masked rise
    c.save(); c.clipRect(skia.Rect.MakeLTRB(MX - 10, 310, 900, 790))
    off = (1 - k_in) * 260 + k_out * -260
    text(c, num, MX - 8, 700 + off, 'serif', 400, PAPER)
    c.restore()
    label(c, f'CHAPTER {num} / 07', 820, 420, lt, 0.15, dur - 0.3, size=LS, rgb=STONE)
    headline(c, [title], 820, 530, lt, 0.2, dur - 0.35, size=96)
    # motif area right-bottom
    motif(c, lt, dur, k_out, (820, 600, W - MX, 770))

def headline_at(c, lines, x, y, t, tin, tout=None, size=HS, rgb=PAPER):
    headline(c, lines, x, y, t, tin, tout, size=size, rgb=rgb)

def sub(c, s, x, y, t, tin, tout=None, size=BS, rgb=STONE, align='left', family='sans'):
    """Body line: rise + fade in, quick fade out."""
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

def knock(c, x, y, w, h, a=0.92):
    rect(c, x, y, w, h, INK, a=a)

def fade_win(t, tin, tout, fin=0.35, fout=0.35):
    return min(out_cubic(ph(t, tin, fin)), 1 - inout_cubic(ph(t, tout, fout))) if tout is not None else out_cubic(ph(t, tin, fin))
