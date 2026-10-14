"""Chapters 12-13 (October work): which donors travel (measured admissions), where we stand (official board), close."""
import math
import numpy as np
from core import *
import data as D
from base import *
from parts import glyph, layout_cells, axis_y, panel, dotc

# ======================================================================== CH 12 · designs that travel
def matrix(c, t, a):
    n, nl = D.ADM['n'], D.ADM['locks']
    cols, p = 62, 14.5
    x0, y0 = 880, 250
    rng = np.random.default_rng(1834)
    lock = np.zeros(n, bool); lock[rng.choice(n, nl, replace=False)] = True
    shown = count(t, S('m1') + 0.4, 2.4, n)
    lit = out_cubic(ph(t, S('m1') + 3.2, 1.0))
    for i in range(int(shown)):
        r, q = divmod(i, cols)
        x, y = x0 + q * p, y0 + r * p
        if lock[i] and lit > 0: circle(c, x, y, 4.4, SIGNAL, a=a * lit)
        else: circle(c, x, y, 3.0, STONE, a=a * 0.7)
    bignum(c, f'{int(shown):,}', MX, 530, t, S('m1') + 0.3, S('m2') - 0.3, size=86)
    sub(c, f'transplants  ·  {D.ADM["runs"]} runs', MX, 575, t, S('m1') + 0.6, S('m2') - 0.3, size=26)
    bignum(c, f'{nl}', MX, 690, t, S('m1') + 3.2, S('m2') - 0.3, size=86, rgb=SIGNAL)
    sub(c, 'locked', MX, 735, t, S('m1') + 3.4, S('m2') - 0.3, size=26, rgb=SIGNAL)

def concentration(c, t, a):
    v = np.array(D.ADM['locks_per_entry'], float)
    x0, y0, x1, y1 = 900, 260, 1680, 640
    panel(c, x0 - 70, y0 - 70, x1 + 140, y1 + 110, a)
    text(c, f'LOCKS PER DONOR · {len(v)} DONORS USED · SORTED', x0, y0 - 34, 'mono', 15, STONE, alpha=a, tracking=1)
    bw = (x1 - x0) / len(v)
    k = out_cubic(ph(t, S('m2') + 0.3, 1.6))
    for i, n in enumerate(v):
        h = (y1 - y0) * n / v.max() * k
        rect(c, x0 + i * bw, y1 - h, max(bw - 1.2, 1), h, PAPER if i < 25 else STONE, a=a * (1 if i < 25 else 0.55))
    cum = np.cumsum(v) / v.sum()
    kc = out_cubic(ph(t, S('m2') + 1.8, 1.4))
    poly(c, [(x0 + (i + 1) * bw, lerp(y1, y0, s)) for i, s in enumerate(cum)], OURS, 2.4, a, upto=kc)
    xs = x0 + 25 * bw; ys = lerp(y1, y0, cum[24])
    if kc >= 0.3:
        ka = a * out_cubic(ph(t, S('m2') + 2.4, 0.5))
        line(c, xs, y1, xs, ys, OURS, 1.4, ka, dash=(4, 5))
        circle(c, xs, ys, 6, OURS, a=ka)
        text(c, f'TOP 25 → {cum[24]:.0%} OF ALL LOCKS', xs + 60, ys + 46, 'mono', 18, OURS, alpha=ka, tracking=1)
        n0 = int((v == 0).sum())
        text(c, f'{n0} DONORS NEVER LOCKED', x1 - 10, y1 - 20, 'mono', 16, STONE, alpha=ka, align='right', tracking=1)
    text(c, 'line: cumulative share of all locks', x0 + 470, y0 + 40, 'sans', 18, OURS, alpha=a * kc)

def lean(c, t, a):
    rows = [('LEAN · ≤ 4 LASERS', D.Q['lean_lock'], PAPER, layout_cells(7, lasers=2, fill=0.55)),
            ('BUSY · 5–6 LASERS', D.Q['busy_lock'], STONE, layout_cells(31, lasers=6, fill=0.9))]
    x0, x1 = 1120, 1700
    def X(v): return lerp(x0, x1, v / 0.4)
    panel(c, 850, 230, 1800, 720, a)
    text(c, 'LOCK RATE ON EACH KIND OF TARGET LAYOUT (RANGE)', 900, 280, 'mono', 15, STONE, alpha=a, tracking=1)
    for v in (0.0, 0.1, 0.2, 0.3, 0.4):
        line(c, X(v), 320, X(v), 660, HAIR, 1, a)
        text(c, f'{v:.0%}', X(v), 690, 'mono', 15, STONE, alpha=a, align='center', tracking=1)
    for i, (nm, (lo, hi), col, cells) in enumerate(rows):
        k = out_cubic(ph(t, S('m3') + 0.5 + i * 0.6, 0.8))
        y = 410 + i * 170
        glyph(c, 960, y, 30, cells, a * k)
        text(c, nm, 1040, y - 46, 'mono', 16, col, alpha=a * k, tracking=1)
        rect(c, X(lo), y - 16, (X(hi) - X(lo)) * k, 32, col, a=a * k * 0.9)
        text(c, f'{lo:.0%}–{hi:.0%}', X(hi) * k + X(lo) * (1 - k) + 14, y + 8, 'mono', 20, col, alpha=a * k, tracking=1)

def two_cards(c, t, a):
    cards = [('LAYOUT SIMILARITY', 'no signal', STONE), ('DONOR DEPTH', f'AUC {D.Q["depth_auc"]:.2f}', PAPER)]
    for i, (k1, k2, col) in enumerate(cards):
        k = out_cubic(ph(t, S('m4') + 0.4 + i * 1.2, 0.6))
        x, y = 900 + i * 460, 300
        rect(c, x, y, 420, 300, col, a=a * k, sw=1.6)
        text(c, k1, x + 30, y + 56, 'mono', 20, STONE, alpha=a * k, tracking=2)
        text(c, '→ predicts a lock?', x + 30, y + 100, 'sans', 24, STONE, alpha=a * k)
        text(c, k2, x + 30, y + 220, 'serif', 72, col, alpha=a * k)

def sealed(c, t, a):
    cells = [1, 1, 1, 1, 2, 3, 1, 4, 1]
    k = out_cubic(ph(t, S('m5') + 0.3, 0.8))
    glyph(c, 1300, 470, 120, cells, a * k, sealed=out_cubic(ph(t, S('m5') + 1.2, 0.8)), lit=[0, 1, 2, 3, 6, 8])
    for i, s in enumerate(('near-perfect mirrors on the walls', 'pinned resonances', 'light, movable masses')):
        sub(c, f'·  {s}', MX, 470 + i * 46, t, S('m5') + 1.6 + i * 0.5, S('t12') - 0.2, size=26, rgb=PAPER)

def ch12(c, t):
    if in_recap(t): recap_card(c, t); return
    if in_title(t): title_card(c, t); return
    a = win(t, S('m1') - 0.4, None)
    cur = cue_at(t)
    seg = {'m1': matrix, 'm2': concentration, 'm3': lean, 'm4': two_cards, 'm5': sealed}
    order = ['m1', 'm2', 'm3', 'm4', 'm5']
    for i, cid in enumerate(order):
        t0 = S(cid); t1 = S(order[i + 1]) if i + 1 < len(order) else CE('m1')
        if t0 - 0.2 <= t < t1: seg[cid](c, t, a * win(t, t0, t1 - 0.35))
    heads = {'m1': ['Every transplant,', 'logged.'], 'm2': ['A few donors', 'do the work.'], 'm3': ['Lean designs', 'travel.'],
             'm4': ['Depth matters.', 'Looks do not.'], 'm5': ['Compact,', 'sealed circuits.']}
    if cur in heads: cue_head(c, t, cur, heads[cur], size=60, hold_to=S('t12') if cur == 'm5' else None)
    bkey = {'m5': 'SCH'}.get(cur, 'ADM')
    ka = takeaway(c, t)
    badge(c, bkey, a * (1 - ka))

# ======================================================================== CH 13 · where we stand
X0, X1 = 860, 1560
def Yb(v): return 420 - v * 250
def Xb(rank): return lerp(X0, X1, (rank - 0.5) / len(D.BOARD))

def board(c, t, a):
    panel(c, X0 - 70, 130, X1 + 300, 720, a)
    bw = (X1 - X0) / len(D.BOARD)
    text(c, 'OFFICIAL ROUND 3 · 67 TEAMS · MEAN LOSS', X0, 170, 'mono', 15, STONE, alpha=a, tracking=1)
    line(c, X0, Yb(0), X1, Yb(0), STONE, 1.2, a, dash=(6, 6))
    text(c, '0 = VOYAGER', X1 + 12, Yb(0) + 5, 'mono', 14, STONE, alpha=a, tracking=1)
    k = out_cubic(ph(t, S('n1') + 0.3, 1.6))
    for b in D.BOARD:
        v = max(min(b['loss'], 1.0), -1.0)
        ours = b['id'] == 's_boehler'
        col = OURS if ours else (SIGNAL if v < 0 else STONE)
        kk = clamp((k * (len(D.BOARD) + 20) - b['rank']) / 20)
        y0, y1 = sorted((Yb(0), Yb(v * kk)))
        rect(c, Xb(b['rank']) - bw * 0.36, y0, bw * 0.72, max(y1 - y0, 1), col, a=a * (1 if ours or v < 0 else 0.5))
    ours = D.OURS_R3
    ka = a * out_cubic(ph(t, S('n1') + 1.6, 0.5))
    line(c, Xb(ours['rank']), Yb(ours['loss']) - 10, Xb(ours['rank']), Yb(0.62), OURS, 1.2, ka)
    text(c, f'N · RANK {ours["rank"]} · {ours["loss"]:+.3f}', Xb(ours['rank']) - 6, Yb(0.62) - 10, 'mono', 17, OURS, alpha=ka, tracking=1)
    r1 = D.BOARD[0]
    text(c, f'RANK 1 {r1["loss"]:+.3f}', Xb(1), Yb(r1['loss']) + 30, 'mono', 15, PAPER, alpha=ka, tracking=1)

def ghost(c, t, a):
    v = D.C2_R3[-1]
    rk = 1 + sum(1 for b in D.BOARD if b['loss'] < v)
    k = out_cubic(ph(t, S('n2') + 0.4, 1.4))
    x = lerp(Xb(D.OURS_R3['rank']), (Xb(rk - 1) + Xb(rk)) / 2, k)
    y0 = Yb(0); y1 = Yb(lerp(D.OURS_R3['loss'], v, k))
    c.drawRect(skia_rect(x - 7, min(y0, y1), 14, abs(y1 - y0)), stroke(OURS, 2.0, a, cap='butt'))
    line(c, X0, Yb(v), X1, Yb(v), OURS, 1, a * k, dash=(3, 6))
    text(c, f'C2 · LOCAL RE-RUN · {v:+.3f} → PLACE {rk}', x + 18, Yb(v) + 26, 'mono', 16, OURS, alpha=a * k, tracking=1)

def pair(c, t, a):
    rows = [('L · submitted', D.P2_L[-1], STONE), ('LC16 · newest', D.P2_LC16[-1], OURS)]
    text(c, f'{D.OCT["p2"]["n"]} PAIRED FRESH LAYOUTS · 4 H', MX, 470, 'mono', 16, STONE, alpha=a, tracking=1)
    for i, (nm, v, col) in enumerate(rows):
        k = out_cubic(ph(t, S('n3') + 0.4 + i * 0.5, 0.8))
        y = 510 + i * 70
        text(c, nm, MX, y + 22, 'sans', 24, col, alpha=a * k)
        rect(c, MX + 230, y, 380 * (-v) / 0.4 * k, 30, col, a=a * k)
        text(c, f'{v:+.3f}', MX + 244 + 380 * (-v) / 0.4 * k, y + 24, 'mono', 20, col, alpha=a * k, tracking=1)
    sub(c, f'difference {D.P2_LC16[-1] - D.P2_L[-1]:+.3f}', MX, 680, t, S('n3') + 1.6, S('n4') - 0.3, size=28, rgb=OURS)

def ceiling(c, t, a):
    lo, hi = D.Q['ceiling']
    k = out_cubic(ph(t, S('n4') + 0.4, 0.8))
    y0, y1 = Yb(lo), Yb(hi)
    rect(c, X0, y0, (X1 - X0) * k, y1 - y0, PAPER, a=a * 0.10)
    for x in np.arange(X0, X0 + (X1 - X0) * k, 18): line(c, x, y1, x + (y1 - y0), y0, PAPER, 1, a * 0.25)
    text(c, f'PHYSICS ESTIMATE  {lo:+.2f} … {hi:+.2f}', X0 + 14, (y0 + y1) / 2 + 7, 'mono', 16, PAPER, alpha=a * k, tracking=1)

def depth_bracket(c, t, a):
    k = out_cubic(ph(t, S('n5') + 0.4, 0.8))
    x = X1 + 40
    for v0, v1, lab, col in ((D.P2_LC16[-1], D.BOARD[0]['loss'], 'DEPTH TO RANK 1', OURS), (D.BOARD[0]['loss'], D.Q['ceiling'][0], 'ROOM BEYOND', PAPER)):
        line(c, x, Yb(v0), x, Yb(v0 + (v1 - v0) * k), col, 3, a)
        for v in (v0, v0 + (v1 - v0) * k): line(c, x - 10, Yb(v), x + 10, Yb(v), col, 2, a)
        text(c, lab, x + 18, (Yb(v0) + Yb(v1)) / 2 + 6, 'mono', 14, col, alpha=a * k, tracking=1)

def ch13(c, t):
    if in_recap(t): recap_card(c, t); return
    if in_title(t): title_card(c, t); return
    a = win(t, S('n1') - 0.4, None)
    cur = cue_at(t)
    if t < S('n6') - 0.1:
        ba = a * win(t, S('n1'), S('n6') - 0.4)
        board(c, t, ba)
        if t >= S('n2'): ghost(c, t, ba)
        if t >= S('n4'): ceiling(c, t, ba)
        if t >= S('n5'): depth_bracket(c, t, ba)
        if S('n3') - 0.2 <= t < S('n4'): pair(c, t, ba * win(t, S('n3'), S('n4') - 0.3))
        heads = {'n1': ['Round three,', 'officially.'], 'n2': ['Our library,', 'same layouts.'], 'n3': ['And it keeps', 'improving.'],
                 'n4': ['Physics', 'leaves room.'], 'n5': ['Next:', 'depth.']}
        if cur in heads: cue_head(c, t, cur, heads[cur], size=60, y=250, hold_to=S('n6') - 0.1 if cur == 'n5' else None)
        badge(c, {'n1': 'OFF', 'n2': 'R3LOCAL', 'n3': 'P2', 'n4': 'EST', 'n5': 'P2'}.get(cur, 'OFF'), ba)
    elif t < S('t13') - 0.05:
        cue_head(c, t, 'n6', ['15 October 2026', 'Anywhere on Earth.'], size=72, y=420)
        sub(c, 'final submission deadline', MX, 590, t, S('n6') + 0.5, S('t13') - 0.3, size=28)
        badge(c, 'RULE', a)
    else:
        headline(c, ['Next: deeper starts,', 'caught in the first hour.'], MX, 430, t, S('t13') - 0.05, None, size=84)
        for k in range(1, NCH + 1):   # every idea, in order: the whole film on one card
            q, r_ = divmod(k - 1, 6)
            kk = out_expo(ph(t, S('t13') + 0.6 + k * 0.08, 0.5))
            x = MX + q * 570; y = 610 + r_ * 62
            text(c, f'{k:02d}', x, y + (1 - kk) * 16, 'mono', 18, STONE, alpha=a * kk, tracking=2)
            text(c, SHORT[k], x + 52, y + (1 - kk) * 16, 'sans', 26, PAPER if k == NCH else STONE, alpha=a * kk)
        text(c, 'LEARN2DESIGN · A LESSON FROM ZERO', W - MX, 1030, 'mono', 16, STONE, alpha=a * out_cubic(ph(t, S('t13') + 1.6, 0.6)), align='right', tracking=2)

def skia_rect(x, y, w, h):
    import skia
    return skia.Rect.MakeXYWH(x, y, w, h)
