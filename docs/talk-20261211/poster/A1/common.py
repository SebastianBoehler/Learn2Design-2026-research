"""Shared SVG helpers and colours for the A1 poster figures. All viewBox units are mm."""
import math
ACC = "#A51E37"; ACCL = "#f3c9cf"; ACCP = "#e9a6a1"       # ours / kept; pale fills
BLU = "#0F4D92"; BLU2 = "#3775BA"                         # named comparison
INK = "#222"; TX = "#444"; G1 = "#555"; G2 = "#8a8a8a"; G3 = "#c4c4c4"; G4 = "#e3e3e3"
FS = 7.3    # ~20.7 pt figure text
FSS = 7.1   # ~20.1 pt
SANS = "Source Sans 3, Helvetica, Arial, sans-serif"


def svg(w, h, body, extra_defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'style="width:{w}mm;height:{h}mm;display:block;overflow:visible" font-family="{SANS}">'
            f'<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{G1}"/></marker>'
            f'<marker id="ah2" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>'
            f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e2e2e2"/>'
            f'<stop offset="1" stop-color="#fafafa"/></linearGradient>'
            f'<radialGradient id="detg" cx="0.25" cy="0.35" r="0.9"><stop offset="0" stop-color="#F6B93B"/>'
            f'<stop offset="1" stop-color="#D2321C"/></radialGradient>{extra_defs}</defs>{body}</svg>')


def t(x, y, s, size=FS, fill=TX, anchor="start", weight=400, extra=""):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" {extra}>{s}</text>')


def line(x1, y1, x2, y2, c=G1, w=0.5, extra=""):
    return f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{w}" {extra}/>'


def poly(pts, c=G1, w=0.6, fill="none", extra=""):
    p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
    return (f'<polyline points="{p}" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" '
            f'stroke-linecap="round" {extra}/>')


def polygon(pts, fill, extra=""):
    return f'<polygon points="{" ".join(f"{x:.2f},{y:.2f}" for x, y in pts)}" fill="{fill}" {extra}/>'


def circle(x, y, r, fill, stroke="none", w=0.5):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'


def vlabel(x, y, s, size=FSS):
    return f'<text transform="translate({x:.2f},{y:.2f}) rotate(-90)" font-size="{size}" fill="{TX}" text-anchor="middle">{s}</text>'


def cross(x, y, d=1.6, c=INK, w=0.6):
    return line(x-d, y-d, x+d, y+d, c, w) + line(x-d, y+d, x+d, y-d, c, w)


def otimes(x, y, r=1.5):
    """stopped chain: circled x"""
    return circle(x, y, r, "#fff", INK, 0.45) + cross(x, y, r*0.62, INK, 0.45)


# ---------- optical component glyphs (flat redraw of the organizers' UIFO icon style) -------
BEAM = "#C1272D"                              # beam red
GLASS = "#D3D9E0"; EDGE = "#4d535a"; DARK = "#2E2A33"; CRYS = "#F2CF3B"; CRYSE = "#A8850A"
DET0, DET1 = "#F6B93B", "#D2321C"


def _rect(x, y, w, h, fill, stroke="none", sw=0.3, extra=""):
    return (f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw:.2f}" {extra}/>')


def _arrow_arc(x0, y0, x1, y1, bend, s, c=INK):
    """small curved arrow (directional beamsplitter) from (x0,y0) to (x1,y1)"""
    mx, my = (x0 + x1)/2 + bend[0], (y0 + y1)/2 + bend[1]
    dx, dy = x1 - mx, y1 - my; n = math.hypot(dx, dy) or 1; ux, uy = dx/n, dy/n
    h = 0.9*s
    tip = [(x1, y1), (x1 - h*ux + 0.5*h*uy, y1 - h*uy - 0.5*h*ux), (x1 - h*ux - 0.5*h*uy, y1 - h*uy + 0.5*h*ux)]
    return (f'<path d="M{x0:.2f},{y0:.2f} Q{mx:.2f},{my:.2f} {x1:.2f},{y1:.2f}" fill="none" stroke="{c}" '
            f'stroke-width="{0.3*s:.2f}"/>' + polygon(tip, c))


def glyph(kind, x, y, c=INK, s=1.0, diag="/", rot=0):
    """component icon centred at (x, y); rot=90 turns mirrors/sources for vertical beams"""
    o = []
    if kind == "laser":
        o += [_rect(x-4*s, y-2.6*s, 8*s, 5.2*s, DARK, "none", 0, f'rx="{0.5*s:.2f}"'),
              _rect(x-3.6*s, y-1.0*s, 7.2*s, 2.0*s, BEAM), _rect(x-3.6*s, y-0.25*s, 7.2*s, 0.5*s, "#f7d3d5")]
    elif kind == "sqz":
        o += [_rect(x-3.4*s, y-2.5*s, 6.6*s, 5.0*s, GLASS, EDGE, 0.3*s, f'rx="{0.4*s:.2f}"'),
              circle(x+3.2*s, y, round(0.8*s, 2), GLASS, EDGE, round(0.3*s, 2))]
        o += [line(x-4.4*s, y+k*1.1*s, x-3.4*s, y+k*1.1*s, INK, 0.35*s) for k in (-1.5, -0.5, 0.5, 1.5)]
        o.append(f'<rect x="{x-1.3*s:.2f}" y="{y-0.9*s:.2f}" width="{2.6*s:.2f}" height="{1.8*s:.2f}" fill="{CRYS}" '
                 f'stroke="{CRYSE}" stroke-width="{0.25*s:.2f}" transform="rotate(-25 {x:.2f} {y:.2f})"/>')
    elif kind == "mirror":
        o += [_rect(x-0.8*s, y-3.6*s, 1.6*s, 7.2*s, GLASS, EDGE, 0.25*s), _rect(x+0.35*s, y-3.6*s, 0.45*s, 7.2*s, INK)]
    elif kind in ("bs", "dbs"):
        d = 3.2*s
        o.append(_rect(x-d, y-d, 2*d, 2*d, GLASS, EDGE, 0.3*s))
        o.append(line(x-d, y+d, x+d, y-d, INK, 0.4*s) if diag == "/" else line(x-d, y-d, x+d, y+d, INK, 0.4*s))
        if kind == "dbs":
            if diag == "/":
                o += [_arrow_arc(x-0.6*d, y-1.6*d, x-1.6*d, y-0.6*d, (-0.5*d, -0.5*d), s),
                      _arrow_arc(x+0.6*d, y+1.6*d, x+1.6*d, y+0.6*d, (0.5*d, 0.5*d), s)]
            else:
                o += [_arrow_arc(x+1.6*d, y-0.6*d, x+0.6*d, y-1.6*d, (0.5*d, -0.5*d), s),
                      _arrow_arc(x-1.6*d, y+0.6*d, x-0.6*d, y+1.6*d, (-0.5*d, 0.5*d), s)]
    elif kind == "det":
        r = 3.0*s
        o += [f'<path d="M{x-1.0*s:.2f},{y-r:.2f} A{r:.2f},{r:.2f} 0 0 1 {x-1.0*s:.2f},{y+r:.2f} z" fill="url(#detg)" '
              f'stroke="{DET1}" stroke-width="{0.2*s:.2f}"/>', _rect(x-1.9*s, y-3.6*s, 0.9*s, 7.2*s, INK)]
    elif kind == "space":
        o.append(_rect(x-3.2*s, y-2.6*s, 6.4*s, 5.2*s, "none", G1, 0.3*s, f'stroke-dasharray="{0.9*s:.2f},{0.6*s:.2f}"'))
    else:
        o.append(circle(x, y, 1.4*s, c))
    g = "".join(o)
    return f'<g transform="rotate({rot} {x:.2f} {y:.2f})">{g}</g>' if rot else g


LAYOUT = [["laser", "mirror", "bs", "mirror"],
          ["sqz", "dbs", "mirror", "mirror"],
          ["mirror", "mirror", "bs", "det"]]


def grid(x0, y0, dx, dy, c=INK, s=1.0, wire=BEAM, ww=0.45, *, layout=LAYOUT):
    out = []
    R, C = len(layout), len(layout[0])
    for r in range(R):
        out.append(line(x0, y0 + r*dy, x0 + (C-1)*dx, y0 + r*dy, wire, ww))
    for k in range(C):
        out.append(line(x0 + k*dx, y0, x0 + k*dx, y0 + (R-1)*dy, wire, ww))
    for r in range(R):
        for k in range(C):
            out.append(glyph(layout[r][k], x0 + k*dx, y0 + r*dy, c, s))
    return "".join(out)


def card(x, y, w=11, h=7, c=G1, crossed=False):
    """small donor-design card: a 2x3 wire grid with mirror ticks"""
    o = [f'<rect x="{x:.2f}" y="{y:.2f}" width="{w}" height="{h}" rx="0.7" fill="#fff" stroke="{c}" stroke-width="0.45"/>']
    gx0, gx1, gy0, gy1 = x + 2, x + w - 2, y + 2.2, y + h - 2.2
    o += [line(gx0, gy0, gx1, gy0, BEAM, 0.35), line(gx0, gy1, gx1, gy1, BEAM, 0.35)]
    for k in range(4):
        xx = gx0 + k*(gx1 - gx0)/3
        o += [_rect(xx - 0.4, gy - 1.1, 0.8, 2.2, GLASS, EDGE, 0.18) for gy in (gy0, gy1)]
    if crossed:
        o += [line(x, y, x + w, y + h, INK, 0.5), line(x + w, y, x, y + h, INK, 0.5)]
    return "".join(o)
