"""Figure 7: our showcase design (data/design.json) drawn in the organizers' UIFO style.

Beam width grows with log10 carrier power (1 W to 3.5 MW); faded: mirrors and beamsplitters with reflectivity
below 1%, beams below 1 W, and sources whose removal changes the loss by less than 0.001 (design_data.py).
"""
import json, math, pathlib
from common import *

D = json.loads((pathlib.Path(__file__).parent / "data/design.json").read_text())
PW = {c: v[0] for c, v in D["power_w"].items()}
PAR = D["params"]
GHOST = 0.2


def refl(c):
    return PAR.get(f"{c} :: reflectivity")


def pw(c):
    if c.startswith("boundary"):
        k = D["boundaries"][c[8:10]]
        if k == "laser":
            return PAR[f"{c} :: power"]
        return PW.get(c + "bhbs", 0.0) if k == "balanced_homodyne" else 0.0
    return PW.get(c, 0.0)


def idle_source(c):
    return abs(D["ablate_dloss"].get(c, 1.0)) < 1e-3


def fig_uifo(P=12.6, x0=6.8, y0=6.8):
    X = lambda c: x0 + c*P
    Y = lambda r: y0 + r*P
    o = PLACE = {}
    # component positions: name -> (x, y, kind, rot, diag)
    for r in (1, 2, 3):
        for c in (1, 2, 3):
            kind, orient = D["centers"][f"{r}{c}"]
            cx, cy, d = X(c), Y(r), 0.31*P
            PLACE[f"center{r}{c}"] = (cx, cy, "dbs" if kind.startswith("directional") else "bs", 0,
                                      "/" if orient in ("left", "right") else "\\")
            PLACE[f"ml{r}{c}"] = (cx - d, cy, "mirror", 0, ""); PLACE[f"mr{r}{c}"] = (cx + d, cy, "mirror", 0, "")
            PLACE[f"mt{r}{c}"] = (cx, cy - d, "mirror", 90, ""); PLACE[f"mb{r}{c}"] = (cx, cy + d, "mirror", 90, "")
    ports = {}
    for k in D["boundaries"]:
        r, c = int(k[0]), int(k[1])
        side = "L" if c == 0 else "R" if c == 4 else "T" if r == 0 else "B"
        ports[k] = side
        bx, by = X(c), Y(r)
        inward = {"L": (1, 0), "R": (-1, 0), "T": (0, 1), "B": (0, -1)}[side]
        mx, my = bx + 0.22*P*inward[0], by + 0.22*P*inward[1]
        sx, sy = bx - 0.12*P*inward[0], by - 0.12*P*inward[1]
        PLACE[f"m{k}"] = (mx, my, "mirror", 90 if side in "TB" else 0, "")
        kind = {"laser": "laser", "squeezer": "sqz", "balanced_homodyne": "det", "detector": "det"}[D["boundaries"][k]]
        rot = {"L": 0, "R": 180, "T": 90, "B": -90}[side]
        if kind == "laser":
            rot = {"L": 0, "R": 0, "T": 90, "B": 90}[side]
        if kind == "det":
            rot = {"L": 180, "R": 0, "T": -90, "B": 90}[side]
        PLACE[f"boundary{k}"] = (sx, sy, kind, rot, "")
    # beam chains along rows and columns
    chains = []
    for r in (1, 2, 3):
        chains.append([f"boundary{r}0", f"m{r}0"] + sum([[f"ml{r}{c}", f"center{r}{c}", f"mr{r}{c}"] for c in (1, 2, 3)], [])
                      + [f"m{r}4", f"boundary{r}4"])
    for c in (1, 2, 3):
        chains.append([f"boundary0{c}", f"m0{c}"] + sum([[f"mt{r}{c}", f"center{r}{c}", f"mb{r}{c}"] for r in (1, 2, 3)], [])
                      + [f"m4{c}", f"boundary4{c}"])
    b = []
    # cell plates
    for r in range(5):
        for c in range(5):
            if (r in (0, 4)) and (c in (0, 4)):
                continue
            if r in (0, 4) or c in (0, 4):
                k = f"{r}{c}"; w, h = (0.62*P, 0.42*P) if ports[k] in "LR" else (0.42*P, 0.62*P)
                live = not idle_source(f"boundary{k}") or D["boundaries"][k] == "balanced_homodyne"
            else:
                w = h = 0.84*P; live = True
            b.append(f'<rect x="{X(c)-w/2:.2f}" y="{Y(r)-h/2:.2f}" width="{w:.2f}" height="{h:.2f}" fill="#f1f1f1" '
                     f'stroke="{"#7a7a7a" if live and (r in (0, 4) or c in (0, 4)) else "#d2d2d2"}" stroke-width="0.2"/>')
    top = math.log10(3.5e6)
    for ch in chains:
        for a, z in zip(ch, ch[1:]):
            p = min(pw(a), pw(z))
            (xa, ya, *_), (xz, yz, *_) = PLACE[a], PLACE[z]
            if p >= 1:
                w = 0.22 + 1.45*min(math.log10(p)/top, 1.0)
                b.append(line(xa, ya, xz, yz, BEAM, w, 'stroke-linecap="butt"'))
            else:
                b.append(line(xa, ya, xz, yz, BEAM, 0.22, f'opacity="{GHOST + 0.05}"'))
    for n, (x, y, kind, rot, diag) in PLACE.items():
        ghost = False
        if kind in ("mirror", "bs") and (refl(n) is not None and refl(n) < 0.01):
            ghost = True
        if kind == "dbs" and pw(n) < 1:
            ghost = True
        if n.startswith("boundary") and kind != "det" and idle_source(n):
            ghost = True
        g = glyph(kind, x, y, INK, 0.36, diag=diag or "/", rot=rot)
        b.append(f'<g opacity="{GHOST}">{g}</g>' if ghost else g)
    return b, PLACE, X, Y


def fig_deep(P=13.2):
    """drawing (5P square) plus a label column with leaders on the right"""
    m = 0.42*P
    b, PL, X, Y = fig_uifo(P, m, m)
    G = 4*P + 2*m                          # drawing size
    LX = G + 3.0                           # label column x

    def lab(y, lines, tx, ty, col=INK):
        o = [line(tx, ty, LX - 1.0, y - 2.2, G1, 0.3), circle(tx, ty, 0.55, G1)]
        for i, s in enumerate(lines):
            o.append(t(LX, y + i*7.0, s, FSS, col, weight=600 if i == 0 else 400))
        return "".join(o)
    arm1 = ((PL["mr31"][0] + PL["ml32"][0])/2, PL["mr31"][1])       # row-3 4 km arm
    arm2 = (PL["mb32"][0], (PL["mb32"][1] + PL["m42"][1])/2)        # column-2 4 km arm
    light = ((PL["mr12"][0] + PL["ml13"][0])/2, PL["mr12"][1])
    sq = PL["boundary14"][:2]
    las = PL["boundary20"][:2]
    b.append(lab(6.0, ["10 g mirrors", "0.8 MW"], light[0], light[1] - 1.2))
    b.append(lab(25.0, ["squeezers:", "no effect"], sq[0] + 1.6, sq[1] + 1.2, G1))
    b.append(lab(45.0, ["3.5 MW", "4 km arms,", "in series"], arm1[0], arm1[1] + 1.4))
    b.append(line(arm2[0] + 1.2, arm2[1], LX - 1.0, 42.8, G1, 0.3) + circle(arm2[0] + 1.2, arm2[1], 0.55, G1))
    return svg(LX + 30, G, "".join(b)), las
