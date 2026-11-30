"""Figure 4 (official checkpoints) and Figure 6 (faster-solver gap bar). Units mm."""
from common import *

# official Round-4 checkpoint means (mean best feasible loss, 10 runs; public organizer data)
CK = [15, 30, 60, 120, 180, 240]
SER = {
    "ours": [0.334, -0.052, -0.178, -0.303, -0.347, -0.418],
    "after": [-0.427, -0.472, -0.540, -0.631, -0.640, -0.692],   # split i042, lab 4-h pair b052 (Ferranti H100, fast solver)
    "seament": [-0.042, -0.465, -0.783, -0.920, -0.930, -0.935],
    "asuka": [-0.872, -0.894, -0.908, -0.912, -0.913, -0.915],
    "wzyfromhust": [-0.855, -0.887, -0.899, -0.901, -0.903, -0.904],
}


def X(m):  # first hour stretched
    return 23.8 + 1.338*m if m <= 60 else 104.1 + 0.3633*(m - 60)


def Y(v):
    return 24.9 - 47.0*v


def fig_chart():
    W, H = 275, 94
    X0, Y1 = 24.1, 71.6
    b = [f'<rect x="{X0}" y="6.1" width="{X(60) - X0:.2f}" height="{Y1 - 6.1:.2f}" fill="#f0f0f0"/>']
    b.append(t(87.9, 12.6, "first hour", FSS, G1, "middle", 600))
    b.append(vlabel(5.2, 39.0, "mean loss ↓"))
    b.append(line(X0, Y(0), X(240), Y(0), "#aaa", 0.4, 'stroke-dasharray="1,1"'))
    for v in [0.4, 0.0, -0.4, -0.8]:
        b.append(line(X0 - 1.3, Y(v), X0, Y(v), G1, 0.4))
        lab = ("+" if v > 0 else ("−" if v < 0 else "")) + (f"{abs(v):.1f}" if v else "0")
        b.append(t(X0 - 2.6, Y(v) + 2.3, lab, FSS, TX, "end"))
    b.append(line(X0, 6.1, X0, Y1, G1, 0.5)); b.append(line(X0, Y1, X(240), Y1, G1, 0.5))
    for m in CK:
        b.append(line(X(m), Y1, X(m), Y1 + 1.4, G1, 0.4))
        b.append(t(X(m), 79.2, str(m), FSS, INK if m <= 60 else TX, "middle", 600 if m <= 60 else 400))
    b.append(t(96.5, 88.6, "minutes (first hour stretched)", FSS, TX, "middle"))
    style = {"wzyfromhust": (BLU2, 0.55, ""), "asuka": (BLU2, 0.55, 'stroke-dasharray="1.6,1"'), "seament": (BLU, 0.7, "")}
    for name in ["wzyfromhust", "asuka", "seament"]:
        c, w, dash = style[name]
        pts = [(X(m), Y(v)) for m, v in zip(CK, SER[name])]
        b.append(poly(pts, c, w, extra=dash))
        b += [circle(x, y, 0.7, c) for x, y in pts]
    pts = [(X(m), Y(v)) for m, v in zip(CK, SER["after"])]
    b.append(poly(pts, INK, 1.1, extra='stroke-dasharray="2.2,1.1"'))
    b += [circle(x, y, 1.0, INK) for x, y in pts]
    pts = [(X(m), Y(v)) for m, v in zip(CK, SER["ours"])]
    b.append(poly(pts, ACC, 1.3))
    b += [circle(x, y, 1.25, ACC) for x, y in pts]
    b.append(t(47.2, 10.7, "+0.334", FSS, ACC, weight=600))
    b.append(t(67.5, 22.6, "−0.052", FSS, ACC, weight=600))
    b.append(t(107.4, 31.2, "−0.178", FSS, ACC, weight=600))
    ga = 107.4
    b.append(line(ga, Y(-0.178) + 1.6, ga, Y(-0.783) - 1.0, INK, 0.4, 'marker-start="url(#ah2)" marker-end="url(#ah2)"'))
    b.append(t(105.0, 40.5, "gap at 1 h: 0.61", FSS, INK, "end", 700))
    lx = 179.3
    b.append(line(X(240) + 1.3, Y(-0.418), lx - 1, Y(-0.418), ACC, 0.45))
    b.append(t(lx, Y(-0.418) + 2.4, "submitted −0.418 (13th)", FS, ACC, weight=700))
    b.append(line(X(240) + 1.3, Y(-0.692), lx - 1, Y(-0.692), INK, 0.45))
    b.append(t(lx, Y(-0.692) + 2.4, "after the challenge −0.692", FS, INK, weight=700))
    labs = [("wzyfromhust (3rd) −0.904", -0.904, 66.5, BLU2, 400), ("asuka (2nd) −0.915", -0.915, 74.4, BLU2, 400),
            ("seament (1st) −0.935", -0.935, 82.3, BLU, 700)]
    for s, v, ty, c, wt in labs:
        b.append(poly([(X(240) + 1.2, Y(v)), (lx - 4.5, Y(v)), (lx - 3.2, ty - 2.3), (lx - 1, ty - 2.3)], c, 0.35))
        b.append(t(lx, ty, s, FS, c, weight=wt))
    return svg(W, H, "".join(b))


def fig_gap():
    W, H = 262, 36
    def S(v): return 6.4 + v/-0.935*(234.1 - 6.4)
    y0, y1 = 15.8, 23.6
    b = [t(6.4, 8.1, "mean loss, deeper →", FSS, TX)]
    b.append(f'<rect x="{S(0):.2f}" y="{y0}" width="{S(-0.935) - S(0):.2f}" height="{y1 - y0:.2f}" fill="#fff"/>')
    b.append(f'<rect x="{S(0):.2f}" y="{y0}" width="{S(-0.418) - S(0):.2f}" height="{y1 - y0:.2f}" fill="{ACCP}"/>')
    b.append(f'<rect x="{S(-0.418):.2f}" y="{y0}" width="{S(-0.549) - S(-0.418):.2f}" height="{y1 - y0:.2f}" fill="{ACC}"/>')
    b.append(f'<rect x="{S(0):.2f}" y="{y0}" width="{S(-0.935) - S(0):.2f}" height="{y1 - y0:.2f}" fill="none" stroke="{INK}" stroke-width="0.35"/>')
    b.append(line(S(-0.935), 13.6, S(-0.935), 27.2, BLU, 0.6))
    b.append(t(259.3, 8.1, "1st place −0.935", FSS, BLU, "end", 600))
    a, c = S(-0.418), S(-0.549)
    b.append(poly([(a, 15.2), (a, 12.2), (c, 12.2), (c, 15.2)], ACC, 0.45))
    b.append(t((a + c)/2, 8.1, "¼ of the gap", FSS, ACC, "middle", 700))
    ci0, ci1, yc = S(-0.418 - 0.01), S(-0.418 - 0.24), 19.7   # 95% CI of the paired gain (final-round-gap.md)
    b.append(line(ci0, yc, ci1, yc, INK, 0.45)); b += [line(x, yc - 1.4, x, yc + 1.4, INK, 0.45) for x in (ci0, ci1)]
    b.append(t(ci1 + 1.8, 21.6, "fast solver −0.549", FS, ACC, weight=700))
    b.append(poly([(a, y1), (a, 26.0), (S(-0.935), 26.0), (S(-0.935), y1)], INK, 0.45))
    b.append(t(171, 33.0, "gap to 1st place", FSS, INK, "middle", 700))
    b.append(t(6.1, 33.0, "0", FSS, TX, "middle"))
    b.append(t(106.2, 33.0, "submitted −0.418", FSS, INK, "end", 700))
    return svg(W, H, "".join(b))
