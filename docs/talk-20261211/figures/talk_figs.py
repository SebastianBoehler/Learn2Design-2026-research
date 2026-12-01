"""Inline SVGs for the Dec 11 talk deck (slides task, uifo, scaffold), at slide scale (1 unit = 1 px).

Data come from the A1 poster sources (../poster/A1: data/design.json, fig_uifo.py), so slide and poster agree.
Run: python3 docs/talk-20261211/figures/talk_figs.py  -> writes figures/out/*.svg; paste each into its slide.
"""
import math, pathlib, sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "poster/A1"))
import fig_uifo  # noqa: E402  (also loads data/design.json)
from common import BEAM  # noqa: E402

D = fig_uifo.D
INK, MID, LIGHT, RULE, ACC = "#111827", "#4B5563", "#9CA3AF", "#E5E7EB", "#A51E37"
FONT = "Inter, Arial, sans-serif"


def T(x, y, s, size=26, fill=MID, anchor="start", weight=400):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" font-family="{FONT}">{s}</text>')


def L(x1, y1, x2, y2, c=RULE, w=2, extra=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}" {extra}/>'


def P(pts, c, w, extra=""):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return f'<polyline points="{p}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" {extra}/>'


def asd(W=900, H=600, label="the strain noise of our design and of Voyager"):
    """log-log strain ASD, Voyager vs our held-out design (loss -0.78)."""
    X0, X1, Y0, Y1 = 120, W - 44, 20, H - 90
    lf0, lf1, ly0, ly1 = math.log10(20), math.log10(5000), -26.0, -23.4
    X = lambda f: X0 + (math.log10(f) - lf0) / (lf1 - lf0) * (X1 - X0)
    Y = lambda a: Y1 - (math.log10(a) - ly0) / (ly1 - ly0) * (Y1 - Y0)
    f, ours, ref = D["freq_hz"], D["asd_design"], D["asd_voyager"]
    b = []
    for e in (-26, -25, -24):
        b.append(L(X0, Y(10**e), X1, Y(10**e), RULE, 2))
        b.append(T(X0 - 14, Y(10**e) + 9, f"10<tspan dy='-12' font-size='18'>−{-e}</tspan>", 24, LIGHT, "end"))
    for v in (20, 100, 1000, 5000):
        b.append(T(X(v), Y1 + 38, str(v), 24, LIGHT, "middle"))
    b.append(T((X0 + X1) / 2, Y1 + 78, "frequency [Hz]", 24, LIGHT, "middle"))
    pr = [(X(a), Y(c)) for a, c in zip(f, ref)]
    po = [(X(a), Y(c)) for a, c in zip(f, ours)]
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pr + po[::-1])
    b.append(f'<polygon points="{poly}" fill="{ACC}" opacity="0.12"/>')
    b.append(P(pr, "#374151", 4))
    b.append(P(po, ACC, 6))
    b.append(L(X0, Y1, X1, Y1, LIGHT, 2))
    b.append(T(X(150), Y(10**-24.05), "Voyager", 30, "#374151", "middle", 600))
    b.append(T(X(1200), Y(10**-25.75), "ours, loss −0.78", 30, ACC, "middle", 600))
    b.append(T(X0 - 96, Y0 + 8, "strain noise [1/√Hz]", 24, LIGHT))
    return (f'<svg aria-label="{label}" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'xmlns="http://www.w3.org/2000/svg">{"".join(b)}</svg>')


def uifo(S=640):
    """Fig 7 drawing (poster fig_uifo) scaled to S px, with leader dots for the slide's labels."""
    Pm = 13.2
    m = 0.42 * Pm
    body, PL, X, Y = fig_uifo.fig_uifo(Pm, m, m)
    G = 4 * Pm + 2 * m
    arm1 = ((PL["mr31"][0] + PL["ml32"][0]) / 2, PL["mr31"][1])
    arm2 = (PL["mb32"][0], (PL["mb32"][1] + PL["m42"][1]) / 2)
    light = ((PL["mr12"][0] + PL["ml13"][0]) / 2, PL["mr12"][1])
    marks = "".join(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="1.6" fill="none" stroke="{ACC}" stroke-width="0.5"/>'
                    for x, y in (arm1, arm2, light))
    nums = "".join(T(x + 1.9, y - 1.9, n, 3.4, ACC, "start", 700) for (x, y), n in
                   ((light, "1"), (arm1, "2"), (arm2, "2")))
    defs = ('<defs><radialGradient id="detg" cx="0.25" cy="0.35" r="0.9"><stop offset="0" stop-color="#F6B93B"/>'
            '<stop offset="1" stop-color="#D2321C"/></radialGradient></defs>')
    return (f'<svg aria-label="Our design on held-out topology 58841202 drawn as a 3 by 3 grid of optics; beam width '
            f'grows with log power; two 4 km arms near 3.5 MW in series and a pair of 10 g mirrors carry the design; '
            f'faded parts are idle" width="{S}" height="{S}" viewBox="0 0 {G:.2f} {G:.2f}" '
            f'xmlns="http://www.w3.org/2000/svg">{defs}{"".join(body)}{marks}{nums}</svg>')


def box(x, y, w, h, title, lines, hot=False, mono=True, fill="#FFFFFF"):
    c = ACC if hot else "#D1D5DB"
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{c}" stroke-width="{3 if hot else 2}"/>']
    fam = "'JetBrains Mono', Menlo, monospace" if mono else FONT
    o.append(f'<text x="{x + 20}" y="{y + 40}" font-size="28" font-weight="600" fill="{ACC if hot else INK}" '
             f'font-family="{fam}">{title}</text>')
    for i, s in enumerate(lines):
        o.append(T(x + 20, y + 76 + i * 32, s, 24, MID))
    return "".join(o)


def arrow(x1, y1, x2, y2, label="", above=True, c="#6B7280"):
    o = [L(x1, y1, x2, y2, c, 3, 'marker-end="url(#ar)"')]
    if label:
        o.append(T((x1 + x2) / 2, (y1 if above else y2) + (-14 if above else 34), label, 24, LIGHT, "middle"))
    return "".join(o)


def scaffold(W=1664, H=650):
    """Agent harness <-> lab CLI (the microscope) <-> GPU runs of the method."""
    b = ['<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
         'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#6B7280"/></marker></defs>']
    # agent harness
    b.append(box(0, 150, 300, 300, "Agent harness", ["Claude Code, Codex", "or any other", "", "proposes ideas,", "reads literature,",
                                                       "decides"], mono=False))
    # lab CLI frame
    lx, lw = 400, 820
    b.append(f'<rect x="{lx}" y="0" width="{lw}" height="{H - 10}" rx="8" fill="#F9FAFB" stroke="{INK}" stroke-width="3"/>')
    b.append(f'<text x="{lx + 28}" y="52" font-size="36" font-weight="600" fill="{INK}" font-family="{FONT}">'
             f'<tspan font-family="\'JetBrains Mono\', Menlo, monospace">lab</tspan> CLI: the microscope</text>')
    b.append(T(lx + 28, 88, "plain commands with --json; no agent loop of its own", 24, LIGHT))
    tools = [("idea", ["tree with lineage,", "hypothesis, author"]),
             ("run", ["Galvani, Ferranti,", "Leonardo; source hash"]),
             ("score", ["paired vs BASE,", "CI, noise floor"]),
             ("basins", ["polish or a", "deeper valley?"]),
             ("atlas", ["landscape of all", "recorded evaluations"]),
             ("review", ["narrowing warnings,", "confirm limits"])]
    for i, (name, lines) in enumerate(tools):
        r, c = divmod(i, 2)
        x, y = lx + 28 + c * 392, 118 + r * 172
        b.append(box(x, y, 372, 150, name, lines, hot=name in ("score", "basins")))
    # GPU runs
    gx, gw = 1320, W - 1320
    b.append(f'<rect x="{gx}" y="60" width="{gw}" height="{H - 130}" rx="6" fill="#FFFFFF" stroke="#D1D5DB" stroke-width="2"/>')
    b.append(T(gx + 20, 104, "GPU runs", 28, INK, weight=600))
    b.append(T(gx + 20, 136, "of the method", 24, LIGHT))
    steps = ["transfer", "coarse race", "(10 frequencies)", "hand-over", "commit", "refine"]
    yy = 196
    for s in steps:
        if s.startswith("("):
            b.append(T(gx + 44, yy - 24, s, 22, LIGHT)); yy += 12; continue
        b.append(f'<circle cx="{gx + 30}" cy="{yy - 8}" r="6" fill="{ACC if s == "coarse race" else LIGHT}"/>')
        b.append(T(gx + 44, yy, s, 26, MID))
        yy += 54
    b.append(L(gx + 20, H - 150, gx + gw - 20, H - 150, RULE, 2))
    b.append(T(gx + 20, H - 112, "evaluation", 24, MID, weight=600))
    b.append(T(gx + 20, H - 82, "recorder", 24, MID, weight=600))
    # arrows
    b.append(arrow(306, 250, 394, 250, "ask"))
    b.append(arrow(394, 350, 306, 350, "verdict", above=False))
    b.append(arrow(1226, 250, 1314, 250, "submit"))
    b.append(arrow(1314, 350, 1226, 350, "pull", above=False))
    return (f'<svg aria-label="Architecture: any agent harness calls the lab command-line tool, which submits GPU runs of '
            f'the method on three clusters and returns paired scores, basin splits, the landscape atlas and review '
            f'warnings" width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
            f'{"".join(b)}</svg>')


if __name__ == "__main__":
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    for name, s in (("asd", asd()), ("uifo", uifo()), ("scaffold", scaffold())):
        (out / f"{name}.svg").write_text(s)
        print(name, len(s.encode()), "bytes")
