"""Shared data and token-driven SVG charts for the style boards (design/boards.py).

Every chart takes a token dict T (bg, ink, mid, light, grid, zero, acc, font, num) so one dataset renders in any style.
Data: the report loaders (official runs, fast-solver runs) and the lock scan polyline of slides/lock.html.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "technical_report/competition_figures"))


def data():
    import figures as R
    runs = R.official_runs()
    grid = sorted({t for c in runs.values() for t, _ in c})
    mean = [float(np.mean([dict(c)[g] for c in runs.values()])) for g in grid]
    s = (HERE.parent / "src/lock.html").read_text()
    pts = re.search(r'<polyline points="([^"]+)"', s).group(1).split()
    lock = [((float(x) - 480) / 97.5, 3 - (float(y) - 30) / 110) for x, y in (p.split(",") for p in pts)]
    ref = {int(c): r["best"] for c, r in json.load(open(ROOT / "technical_report/competition_figures/r3_s2ft_reference.json")).items()}
    fast = R.fast_runs("fr3dff")
    return dict(runs=runs, grid=grid, mean=mean, lock=lock, ref=ref, fast=fast)


def _t(T, x, y, s, size=None, fill=None, anchor="start", weight=400, mono=False):
    fam = T["num"] if mono else T["font"]
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size or T["fs"]}" fill="{fill or T["light"]}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{s}</text>')


def _l(x1, y1, x2, y2, c, w=2, extra=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}" {extra}/>'


def _p(pts, c, w, extra=""):
    return f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def num(v, d=2):
    return ("−" if v < 0 else "+" if v > 0 else "") + f"{abs(v):.{d}f}"


def svg(W, H, body):
    return f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="display:block;overflow:visible">{body}</svg>'


def runs_chart(T, D, W=1100, H=600, mean_col=None, label=True, ylab=True):
    """Ten official runs over four hours, their mean; band below zero."""
    x0, x1, y0, y1 = 100, W - 40, 20, H - 70
    X = lambda m: x0 + m / 240 * (x1 - x0)  # noqa: E731
    Y = lambda v: y0 + (0.6 - v) / 1.4 * (y1 - y0)  # noqa: E731
    mc = mean_col or T["acc"]
    b = [f'<rect x="{x0}" y="{Y(0):.1f}" width="{x1 - x0}" height="{Y(-0.8) - Y(0):.1f}" fill="{T["acc"]}" opacity="{T.get("band", 0.06)}"/>']
    for v in (0.4, 0.0, -0.4, -0.8):
        b.append(_l(x0, Y(v), x1, Y(v), T["zero"] if v == 0 else T["grid"], 2))
        if ylab:
            b.append(_t(T, x0 - 18, Y(v) + 10, num(v, 1) if v else "0", anchor="end", mono=True))
    for m in (0, 60, 120, 180, 240):
        b.append(_t(T, X(m), y1 + 46, f"{m // 60} h", anchor="middle", mono=True))
    b.append(f'<clipPath id="rc{id(T) % 997}"><rect x="{x0}" y="{y0}" width="{x1 - x0 + 20}" height="{y1 - y0}"/></clipPath><g clip-path="url(#rc{id(T) % 997})">')
    for k in sorted(D["runs"]):
        b.append(_p([(X(t), Y(v)) for t, v in D["runs"][k]], T["mid"], 2.5, f'opacity="{T.get("runop", 0.45)}"'))
    b.append("</g>")
    b.append(_p([(X(t), Y(v)) for t, v in zip(D["grid"], D["mean"])], mc, 7))
    b += [f'<circle cx="{X(t):.1f}" cy="{Y(v):.1f}" r="8" fill="{mc}"/>' for t, v in zip(D["grid"], D["mean"])]
    if label:
        b.append(_t(T, X(240), Y(D["mean"][-1]) + 54, f"mean {num(D['mean'][-1], 3)}", 34, mc, "end", 600))
        b.append(_t(T, x0 + 16, Y(-0.8) - 18, "better than Voyager", fill=T["acc"]))
    return svg(W, H, "".join(b))


def lock_chart(T, D, W=900, H=560, window=True):
    """Loss along one tuning of a deep design: below zero only inside a 0.002° window."""
    x0, x1, y0, y1 = 90, W - 30, 30, H - 90
    X = lambda u: x0 + (u + 4) / 8 * (x1 - x0)  # noqa: E731
    Y = lambda v: y0 + (3 - v) / 4 * (y1 - y0)  # noqa: E731
    b = []
    if window:
        b.append(f'<rect x="{X(-1.0):.1f}" y="{y0}" width="{X(1.0) - X(-1.0):.1f}" height="{y1 - y0}" fill="{T["acc"]}" opacity="{T.get("band", 0.06) * 1.6:.2f}"/>')
    for v in (3, 2, 1, 0, -1):
        b.append(_l(x0, Y(v), x1, Y(v), T["zero"] if v == 0 else T["grid"], 2) + _t(T, x0 - 16, Y(v) + 10, num(v, 0) if v else "0", anchor="end", mono=True))
    for u in (-4, -2, 0, 2, 4):
        b.append(_t(T, X(u), y1 + 44, num(u, 0) if u else "0", anchor="middle", mono=True))
    b.append(_t(T, (x0 + x1) / 2, y1 + 84, "change of one tuning, thousandths of a degree", fill=T["mid"], anchor="middle"))
    b.append(_p([(X(u), Y(v)) for u, v in D["lock"]], T["ink"], 5))
    neg = [(X(u), Y(v)) for u, v in D["lock"] if v < 0]
    if neg:
        b.append(_p(neg, T["acc"], 7))
    b.append(f'<circle cx="{X(0):.1f}" cy="{Y(min(v for _, v in D["lock"])):.1f}" r="12" fill="{T["acc"]}"/>')
    return svg(W, H, "".join(b))


def speed_chart(T, D, W=760, H=600):
    """Paired per-topology loss: reference simulator vs fast solver, ten Round-3 topologies."""
    x0, y0, y1 = 100, 20, H - 110
    Xc = [260, 560]
    Y = lambda v: y0 + (-0.25 - v) / 0.67 * (y1 - y0)  # noqa: E731
    b = []
    for v in (-0.3, -0.5, -0.7, -0.9):
        b.append(_l(x0, Y(v), W - 10, Y(v), T["grid"], 2) + _t(T, x0 - 16, Y(v) + 10, num(v, 1), anchor="end", mono=True))
    for c in range(1, 11):
        b.append(_l(Xc[0], Y(D["ref"][c]), Xc[1], Y(D["fast"][c]), T["grid"], 3))
    for i, (d, col, a) in enumerate(((D["ref"], T["mid"], "reference"), (D["fast"], T["acc"], "fast solver"))):
        v = [d[c] for c in range(1, 11)]
        b += [f'<circle cx="{Xc[i]}" cy="{Y(y):.1f}" r="10" fill="{col}"/>' for y in v]
        m = sum(v) / 10
        b.append(_l(Xc[i] - 50, Y(m), Xc[i] + 50, Y(m), T["ink"], 6))
        b.append(_t(T, Xc[i] + 62, Y(m) + 10, num(m, 2), fill=T["ink"], weight=600, mono=True))
        b.append(_t(T, Xc[i], y1 + 56, a, fill=T["ink"] if i else T["mid"], anchor="middle", weight=600 if i else 400))
    return svg(W, H, "".join(b))


FUNNEL = [(278, "278", "library designs"), (219, "219", "starts on the new topology"), (16, "16", "survive screening"),
          (16, "2 × 8", "parallel Adam runs"), (2, "2", "kept at commit"), (1, "1", "final result")]
