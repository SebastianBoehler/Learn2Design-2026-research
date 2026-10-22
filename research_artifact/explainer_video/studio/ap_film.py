"""Approach explainer: one frame per time t. Direction A (flat diagram) carries the film; B (tabletop model) is used for the
hero shots: the two-knob landscape (beat 4), the drop (beat 8) and the recap (beat 13). Captions are the voice lines."""
import numpy as np
import skia
from core import text, text_width, argb, mix, clamp, ph, INK, PAPER, STONE, HAIR
import ap_script as S
import ap_beats1 as B1, ap_beats2 as B2, ap_physics as PH
import ex_scenes as X, ex_flat as F, ex_table as TB, ex_hud as U

W, H = 1920, 1080
SCENE = {'trap': (X.trap, F), 'audition': (X.audition, TB), 'split': (X.leader_copy, F)}
DRAW = {'detector': B1.b_detector, 'interfere': PH.b_interfere, 'power': PH.b_power, 'cavity': PH.b_cavity,
        'squeeze': PH.b_squeeze, 'knobs': B1.b_knobs, 'score': B1.b_score, 'landscape': B1.b_landscape,
        'insight': B2.b_insight, 'library': B2.b_library, 'commit': B2.b_commit, 'result': B2.b_result,
        'after': B2.b_after, 'recap': B2.b_recap}
_BG = None

def warp(b, lt, dur, T0):
    """Scene clocks pinned to the voice: (scene time, beat time) anchors, linear in between."""
    L = lambda cid: S.local(cid, T0)
    A = {'trap': [(0, 0), (4.6, L('t2') - 0.2), (8.2, L('t3') - 0.1), (12.5, dur)],
         'audition': [(0, 0), (3.3, L('a2')), (14.5, dur)],
         'split': [(0, 0), (1.6, L('x1') + 1.0), (10.6, L('x2')), (14.5, dur)]}[b]
    bt = [max(a[1], 0.0) for a in A]
    for i in range(1, len(bt)): bt[i] = max(bt[i], bt[i - 1] + 0.5)
    return float(np.interp(lt, bt, [a[0] for a in A]))

def background(c):
    global _BG
    if _BG is None:
        _BG = skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(W * 0.5, H * 0.42), W * 0.78,
                         [argb(mix(INK, (255, 255, 255), 0.45)), argb(INK), argb(mix(INK, HAIR, 0.5))], [0, 0.6, 1]))
    c.drawRect(skia.Rect.MakeWH(W, H), _BG)

def wrap(s, n=68):
    out, line = [], ''
    for w in s.split():
        if len(line) + len(w) + 1 > n and line: out.append(line); line = w
        else: line = (line + ' ' + w).strip()
    return out + [line] if line else out

def captions(c, t):
    s, frac = S.caption_at(t)
    if not s: return
    rows = wrap(s); pages = [rows[i:i + 2] for i in range(0, len(rows), 2)]   # two-line pages, timed by length
    w_ = np.cumsum([sum(len(r) for r in pg) for pg in pages]); lines = pages[int(np.searchsorted(w_ / w_[-1], frac, side='right'))]
    w = max(text_width(ln, 'sans', 40) for ln in lines) + 60; h = 50 * len(lines) + 26
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(W / 2 - w / 2, H - 52 - 50 * len(lines) + 4, w, h), 18, 18),
                skia.Paint(AntiAlias=True, Color=argb(INK, 0.82)))
    for i, ln in enumerate(lines):
        y = H - 52 - (len(lines) - 1 - i) * 50
        text(c, ln, W / 2, y, 'sans', 40, mix(PAPER, STONE, 0.25), align='center')

def frame(t, scale=1, captions_on=True, fades=True):
    b, lt, dur, T0 = S.beat_at(t)
    s = skia.Surface(int(W * scale), int(H * scale))
    with s as c:
        c.scale(scale, scale); c.clear(argb(INK)); background(c)
        if b in SCENE:
            fn, mod = SCENE[b]; st = fn(warp(b, lt, dur, T0)); st.caption = ''
            P = mod.scene(c, st, st.view)
            if st.lens: mod.lens(c, st)
            U.axis_hint(c)
            for f in st.hud: f(c, P)
        else:
            DRAW[b](c, lt, dur, T0)
        f = min(clamp(lt / 0.3), clamp((dur - lt) / 0.3))                  # a short dip to paper between beats
        if f < 1 and fades: c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=argb(INK, 1 - f)))
        if captions_on: captions(c, t)
    return s.makeImageSnapshot()
