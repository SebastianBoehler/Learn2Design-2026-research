"""F8 (GraviTune bands and the open-circulator-port vacuum check). Rendered by paperfigs.py.

Data:
* ours: best design per band among the 152 band designs that the reference simulator, a refined reference and our
  solver all evaluate as feasible (D/verify/t2_all.jsonl, t1_bands.jsonl; 2 h Galvani runs, 800-entry broadband
  library); broadband: deepest Round-3 design (D/verify/r3_fac1.jsonl, 4 h). Same rule as the submitted report's
  figures.verified_bands().
* GraviTune: best re-scored design per band, full template or pruned with vacuum at open circulator ports
  (docs/research/data/2026-10-20-gravitune-bands-rescore.json); single-band = band had dedicated runs.
* b: the three pruned designs checked in Finesse (docs/research/2026-10-20-finesse-crosscheck.md:130-139).
"""
import json
from pathlib import Path

import common as C
from paperfigs import set_fs

ROOT = Path(__file__).resolve().parents[2]
VERIFY = ROOT / ".journal/day-review-20261011/fused2/data/verify"
GT = ROOT / "docs/research/data/2026-10-20-gravitune-bands-rescore.json"
# band edges in Hz (differometor-fast src/difo/data/gravitune_grids.json, lo_hz/hi_hz)
EDGES = {"broadband": (20, 5000), "cosmology": (10, 30), "supernova": (200, 1000), "post_merger": (800, 3000),
         "narrow_post_merger": (2500, 3500), "4_8": (4, 8), "5_10": (5, 10), "5_29": (5, 29), "5_1379": (5, 1379),
         "6_1000": (6, 1000), "29_166": (29, 166), "166_954": (166, 954), "954_5500": (954, 5500),
         "1379_2753": (1379, 2753), "2753_4126": (2753, 4126), "4126_5500": (4126, 5500),
         **{f"continuous_{k}": ((10, 100) if k == 1 else (100 * (k - 1), 100 * k)) for k in range(1, 11)}}
NAMES = {"broadband": "broadband", "cosmology": "cosmology", "supernova": "supernova", "post_merger": "post-merger",
         "narrow_post_merger": "narrow PM"}
# (stock differometor 0.0.5, with vacuum at open circulator ports; Finesse 3 equals the latter)
VAC = [(-1.1354, 0.60957), (-1.0448, 0.66364), (-0.9825, 0.71068)]


def ours():
    best = {}
    for f in ("t2_all", "t1_bands"):
        for v in map(json.loads, open(VERIFY / f"{f}.jsonl")):
            if v["feasible_plain"] and v["feasible_refined"] and v["feasible_fast"]:
                best[v["band"]] = min(best.get(v["band"], 9.0), v["loss_refined"])
    best["broadband"] = min(v["loss_refined"] for v in map(json.loads, open(VERIFY / "r3_fac1.jsonl"))
                            if v["feasible_refined"])
    return best


def gravitune():
    out = {}
    for b, d in json.load(open(GT))["bands"].items():
        v = [d["full"]["all"]["best"]]
        vac = (d.get("simplified") or {}).get("vac") or {}
        if isinstance(vac, dict) and vac.get("best") is not None:
            v.append(vac["best"])
        out[b] = (min(v), d["runs"]["single"] > 0)
    return out


def label(b):
    lo, hi = EDGES[b]
    return NAMES.get(b, f"{lo}–{hi}")


def square(x, y, s, c, filled):
    return (f'<rect x="{x - s:.2f}" y="{y - s:.2f}" width="{2 * s}" height="{2 * s}" '
            f'fill="{c if filled else "#fff"}" stroke="{c}" stroke-width="0.5"/>')


def bands_panel(x0, x1, ya, yb):
    fs, fss = C.FS, C.FSS
    me, gt = ours(), gravitune()
    bands = sorted(me, key=lambda b: EDGES[b])
    vmax, vmin = 1.2, -1.45
    Y = lambda v: ya + (vmax - v) / (vmax - vmin) * (yb - ya)
    dx = (x1 - x0) / len(bands)
    X = lambda i: x0 + (i + 0.5) * dx
    b = [C.t(2, 6.5, "a  Best design per GraviTune band (ordered by lower band edge)", fs, C.INK, weight=600)]
    b.append(C.vlabel(7, (ya + yb) / 2, "loss, lower is deeper"))
    b.append(C.line(x0 - 2, ya, x0 - 2, yb, C.G1, 0.45))
    for v, lab in [(1.0, "+1.0"), (0.5, "+0.5"), (0, "0"), (-0.5, "−0.5"), (-1.0, "−1.0")]:
        b.append(C.line(x0 - 3.3, Y(v), x0 - 2, Y(v), C.G1, 0.4))
        b.append(C.t(x0 - 4.5, Y(v) + 1.8, lab, fss, C.TX, "end"))
        if v:
            b.append(C.line(x0, Y(v), x1, Y(v), C.G4, 0.3))
    b.append(C.line(x0, Y(0), x1, Y(0), "#aaa", 0.4, 'stroke-dasharray="1,1"'))
    for i, band in enumerate(bands):
        g, single = gt[band]
        b.append(C.line(X(i), Y(g), X(i), Y(me[band]), C.G3, 0.6))
        b.append(square(X(i), Y(g), 1.05, C.BLU, single))
        b.append(C.circle(X(i), Y(me[band]), 1.15, C.ACC))
        lx, ly = X(i) + 1.2, yb + 4.0
        named = band in NAMES
        b.append(C.t(lx, ly, label(band), 0.9 * fss, C.INK if named else C.TX, "end", 600 if named else 400,
                     f'transform="rotate(-50 {lx:.2f} {ly:.2f})"'))
    # legend in the empty upper right
    lx, ly = x0 + 6.6 * dx, ya + 1.5
    b.append(C.circle(lx, ly, 1.15, C.ACC) + C.t(lx + 3, ly + 1.8, "ours, best verified design", fss, C.ACC, weight=600))
    b.append(square(lx, ly + 7, 1.05, C.BLU, True)
             + C.t(lx + 3, ly + 8.8, "GraviTune, optimised for this band alone", fss, C.BLU))
    b.append(square(lx, ly + 14, 1.05, C.BLU, False)
             + C.t(lx + 3, ly + 15.8, "GraviTune, optimised jointly with other bands", fss, C.BLU))
    return "".join(b)


def vacuum_panel(x0, x1, ya, yb):
    fs, fss = C.FS, C.FSS
    vmax, vmin = 0.9, -1.25
    Y = lambda v: ya + (vmax - v) / (vmax - vmin) * (yb - ya)
    xs, xv = x0 + 9, x1 - 17
    b = [C.t(x0 - 14, 6.5, "b  Pruned GraviTune designs", fs, C.INK, weight=600),
         C.t(x0 - 14, 13.5, "vacuum added at open", fss, C.TX), C.t(x0 - 14, 19.5, "circulator ports", fss, C.TX)]
    b.append(C.line(x0, ya, x0, yb, C.G1, 0.45))
    for v, lab in [(0.5, "+0.5"), (0, "0"), (-0.5, "−0.5"), (-1.0, "−1.0")]:
        b.append(C.line(x0 - 1.3, Y(v), x0, Y(v), C.G1, 0.4))
        b.append(C.t(x0 - 2.5, Y(v) + 1.8, lab, fss, C.TX, "end"))
    b.append(C.line(x0, Y(0), x1, Y(0), "#aaa", 0.4, 'stroke-dasharray="1,1"'))
    for s, v in VAC:
        b.append(C.line(xs, Y(s), xv, Y(v), C.G3, 0.6))
        b.append(C.circle(xs, Y(s), 1.0, C.G2))
        b.append(C.circle(xv, Y(v), 1.0, C.INK))
        b.append(f'<circle cx="{xv:.2f}" cy="{Y(v):.2f}" r="2.1" fill="none" stroke="{C.BLU}" stroke-width="0.45"/>')
    b.append(C.t(xs + 2.5, Y(VAC[0][0]) + 3.6, "−1.135", fss, C.G1))
    b.append(C.t(xv + 3.2, Y(VAC[0][1]) + 3.0, "+0.61", fss, C.INK, "start", 700))
    b.append(C.t(xs, yb + 6.2, "as scored", fss, C.TX, "middle"))
    b.append(C.t(xv, yb + 6.2, "with vacuum", fss, C.INK, "middle", 600))
    b.append(C.t(x1, yb + 12.2, "○ Finesse 3 agrees", fss, C.BLU, "end"))
    return "".join(b)


def f8():
    W, H = 275, 101
    set_fs(W)
    return C.svg(W, H, bands_panel(24, 186, 14, 74) + vacuum_panel(218, 274, 30, 78))
