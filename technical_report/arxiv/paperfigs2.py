"""F6 (coarse-first: poster landscapes + paired per-topology slopes) and F7 (deep-design schematic).

Rendered by paperfigs.py. Landscapes are the poster's 600-dpi renders (docs/talk-20261211/poster/A1/assets).
"""
import base64
import json

import numpy as np

import common as C
import fig3d_a1
import figures as data
from paperfigs import set_fs, num


# ---------- F6 a: the three landscape panels ------------------------------------------------
def landscape(k, x, y, w):
    a = json.loads((fig3d_a1.ASSETS / "fig5_anchors.json").read_text())[str(k)]
    h = w * a["h"] / a["w"]
    img = base64.b64encode((fig3d_a1.ASSETS / f"fig5_{k}.png").read_bytes()).decode()
    ov = fig3d_a1.overlay(k)
    ov = ov[ov.index(">") + 1:ov.rindex("</svg>")]
    out = [f'<clipPath id="lc{k}"><rect x="{x}" y="{y}" width="{w}" height="{h:.2f}" rx="{2.5 if k == 3 else 0}"/></clipPath>',
           f'<g clip-path="url(#lc{k})"><image href="data:image/png;base64,{img}" x="{x}" y="{y}" width="{w}" '
           f'height="{h:.2f}" preserveAspectRatio="none"/>',
           f'<svg x="{x}" y="{y}" width="{w}" height="{h:.2f}" viewBox="0 0 {a["w"]} {a["h"]}">{ov}</svg></g>']
    if k == 3:
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h:.2f}" rx="2.5" fill="none" stroke="#bdbdbd" stroke-width="0.35"/>')
    return "".join(out)


def concept(y0):
    fs, fss = C.FS, C.FSS
    b = [C.t(2, y0 + 6.5, "a  The coarse-first method (schematic)", fs, C.INK, weight=600)]
    heads = [("Start", "at all transferred designs"), ("Stop", "those stuck in shallow basins (×)"),
             ("Full-grid checks", "polish the best valley")]
    P = 84.0
    for k, (t1, t2) in enumerate(heads):
        x = 2 + k * 91
        b.append(C.circle(x + 3, y0 + 15.2, 3.0, C.ACC) + C.t(x + 3, y0 + 16.9, str(k + 1), 4.6, "#fff", "middle", 700))
        b.append(C.t(x + 8.5, y0 + 17.0, t1, 1.05 * fs, C.INK, weight=700))
        b.append(C.t(x + 8.5, y0 + 23.6, t2, fss, C.TX))
        b.append(landscape(k + 1, x, y0 + 27, P))
    return "".join(b)


# ---------- F6 b: paired per-topology slopes ------------------------------------------------
PANELS = [("r4_30", "Round 4, 30 min"), ("held_30", "held-out, 30 min"), ("r4_4h", "Round 4, 4 h")]


def slopes(y0, sets):
    fs, fss = C.FS, C.FSS
    b = [C.t(2, y0 + 6.5, "b  Per topology, paired by topology and seed (faster solver, A100)", fs, C.INK, weight=600)]
    ya, yb = y0 + 33, y0 + 86
    Y = lambda v: ya + (0.32 - v) / 1.17 * (yb - ya)
    x_axis = 24
    b.append(C.vlabel(7, (ya + yb) / 2, "loss, lower is deeper"))
    b.append(C.line(x_axis, ya, x_axis, yb, C.G1, 0.45))
    for v in (0.2, 0.0, -0.4, -0.8):
        b.append(C.line(x_axis - 1.3, Y(v), x_axis, Y(v), C.G1, 0.4))
        lab = "0" if v == 0 else ("+" if v > 0 else "−") + f"{abs(v):.1f}"
        b.append(C.t(x_axis - 2.4, Y(v) + 1.7, lab, fss, C.TX, "end"))
    b.append(C.line(x_axis, Y(0), 272, Y(0), "#aaa", 0.35, 'stroke-dasharray="1,1"'))
    for i, (key, title) in enumerate(PANELS):
        ctl, cf = map(np.asarray, sets[key])
        mu, lo, hi = data.boot(cf - ctl)
        wins = int((cf < ctl).sum())
        px = 32 + i * 82
        xl, xr = px + 14, px + 52
        strong = hi < 0
        col = C.ACC if strong else C.G1
        b.append(C.t((xl + xr) / 2, y0 + 15, title, 1.02 * fs, C.INK, "middle", 700))
        b.append(C.t((xl + xr) / 2, y0 + 21.5, f"{num(-mu)} deeper, {wins} of {len(cf)}", fss, col, "middle", 700))
        b.append(C.t((xl + xr) / 2, y0 + 27.5, f"95% CI {num(-hi)} to {num(-lo)}", fss, col, "middle"))
        for a, c in zip(ctl, cf):
            b.append(C.line(xl, Y(a), xr, Y(c), C.G3, 0.45))
        b += [C.circle(xl, Y(a), 0.95, C.ACCP) for a in ctl]
        b += [C.circle(xr, Y(c), 0.95, C.ACC) for c in cf]
        b.append(C.line(xl - 6, Y(ctl.mean()), xl - 2, Y(ctl.mean()), C.ACCP, 1.2))
        b.append(C.line(xr + 2, Y(cf.mean()), xr + 6, Y(cf.mean()), C.ACC, 1.0))
        b.append(C.t(xl, yb + 6.5, "submitted, rerun", fss, C.TX, "middle"))
        b.append(C.t(xr, yb + 6.5, "coarse-first", fss, C.ACC, "middle", 600))
    b.append(C.t(2, yb + 13.5, "pale: submitted method rerun on the same solver;  bars: means", fss, C.G2))
    return "".join(b)


def f6():
    W = 275
    set_fs(W)
    sets = data.coarse_sets()
    return C.svg(W, 222, concept(0) + slopes(116, sets))


# ---------- F7: how the deep designs work -------------------------------------------------
def push(x, y, c=C.ACC):
    """radiation-pressure double arrow on a light mirror"""
    return C.line(x - 3.2, y, x + 3.2, y, c, 0.45, 'marker-start="url(#ah3)" marker-end="url(#ah3)"')


def f7():
    W, H = 275, 80
    fs, fss = set_fs(W)
    ah3 = ('<marker id="ah3" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4" markerHeight="4" '
           f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{C.ACC}"/></marker>')
    b = [C.t(2, 6.5, "a  Two or more 4 km arms in series, each near 3.5 MW (schematic)", fs, C.INK, weight=600)]
    y = 36
    b.append(C.line(14, y, 44, y, C.G2, 0.5))
    b.append(C.glyph("laser", 10, y, C.INK, 0.8))
    b.append(C.glyph("bs", 30, y, C.INK, 0.8))
    b.append(C.line(30, y + 3, 30, y + 14, C.G2, 0.5))
    b.append(C.glyph("det", 30, y + 17, C.INK, 0.8))
    b.append(C.t(35, y + 18.5, "detector", fss, C.TX))
    b.append(C.line(30, y - 3, 30, y - 12, C.G3, 0.5, 'stroke-dasharray="1,0.8"'))
    b.append(C.glyph("sqz", 30, y - 15, C.G3, 0.8))
    b.append(C.t(36, y - 14, "injected squeezer: barely matters", fss, C.G2))
    for xa, xb, lab in [(46, 94, "arm 1: 4 km"), (112, 160, "arm 2: 4 km")]:
        b.append(f'<rect x="{xa}" y="{y - 1.5}" width="{xb - xa}" height="3" fill="{C.ACC}"/>')
        b.append(C.glyph("mirror", xa - 1, y, C.INK, 0.8) + C.glyph("mirror", xb + 1, y, C.INK, 0.8))
        b.append(C.t((xa + xb) / 2, y - 4.5, lab, fss, C.INK, "middle", 600))
        b.append(C.t((xa + xb) / 2, y + 8.0, "≈ 3.5 MW", fss, C.ACC, "middle", 700))
        b.append(push(xb + 1, y - 7.5))
    b.append(C.line(96, y, 110, y, C.G2, 0.5))
    b.append(C.glyph("bs", 103, y, C.INK, 0.7))
    b.append(C.t(103, y + 14.5, "directional", fss, C.TX, "middle"))
    b.append(C.t(103, y + 20.5, "beamsplitter", fss, C.TX, "middle"))
    b.append(C.t(167, y - 6.0, "light mirrors (0.01 kg)", fss, C.ACC, weight=700))
    b.append(C.t(167, y + 0.5, "move under", fss, C.ACC))
    b.append(C.t(167, y + 7.0, "radiation pressure", fss, C.ACC))
    # b: noise picture
    x0 = 211
    b.append(C.t(x0, 6.5, "b  Radiation pressure in the arms", fs, C.INK, weight=600))
    cx, cy = 236, 34
    b.append(C.line(cx - 15, cy, cx + 15, cy, C.G3, 0.35) + C.line(cx, cy - 15, cx, cy + 15, C.G3, 0.35))
    b.append(C.circle(cx, cy, 7.5, "none", C.G2, 0.45))
    b.append(f'<ellipse cx="{cx}" cy="{cy}" rx="13" ry="3.2" transform="rotate(-35 {cx} {cy})" fill="{C.ACCL}" '
             f'fill-opacity="0.7" stroke="{C.ACC}" stroke-width="0.6"/>')
    b.append(C.t(cx, cy + 20.5, "grey: no squeezing", fss, C.G2, "middle"))
    b.append(C.t(cx + 12, cy - 10, "squeezed", fss, C.ACC, weight=700))
    b.append(C.t(x0, 69, "rigid mirrors instead:", fss, C.TX))
    b.append(C.t(x0, 75.5, "signal 10³–10⁵ × weaker", fss, C.INK, weight=700))
    return C.svg(W, H, "".join(b), ah3)
