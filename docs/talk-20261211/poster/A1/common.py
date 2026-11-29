"""Shared SVG helpers and colours for the A1 poster figures. All viewBox units are mm."""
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
            f'<stop offset="1" stop-color="#fafafa"/></linearGradient>{extra_defs}</defs>{body}</svg>')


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


# ---------- optical component glyphs -------------------------------------------------------
def glyph(kind, x, y, c=INK, s=1.0):
    if kind == "laser":
        return f'<rect x="{x-4*s:.2f}" y="{y-2.6*s:.2f}" width="{8*s:.2f}" height="{5.2*s:.2f}" fill="{c}"/>'
    if kind == "mirror":
        return f'<rect x="{x-0.9*s:.2f}" y="{y-4*s:.2f}" width="{1.8*s:.2f}" height="{8*s:.2f}" fill="{c}"/>'
    if kind == "bs":
        return (f'<rect x="{x-3.4*s:.2f}" y="{y-3.4*s:.2f}" width="{6.8*s:.2f}" height="{6.8*s:.2f}" fill="#fff" '
                f'stroke="{c}" stroke-width="{0.55*s:.2f}"/>' + line(x-3.4*s, y+3.4*s, x+3.4*s, y-3.4*s, c, 0.7*s))
    if kind == "sqz":
        return f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{4.2*s:.2f}" ry="{2.4*s:.2f}" fill="#fff" stroke="{c}" stroke-width="{0.8*s:.2f}"/>'
    if kind == "det":
        return f'<path d="M{x-1.2*s:.2f},{y-3.6*s:.2f} A{3.6*s:.2f},{3.6*s:.2f} 0 0 1 {x-1.2*s:.2f},{y+3.6*s:.2f} z" fill="{c}"/>'
    if kind == "space":
        return line(x-4*s, y, x+4*s, y, G2, 0.6)
    return circle(x, y, 1.4*s, c)


LAYOUT = [["laser", "mirror", "bs", "mirror"],
          ["sqz", "bs", "mirror", "mirror"],
          ["mirror", "mirror", "bs", "det"]]


def grid(x0, y0, dx, dy, c=INK, s=1.0, wire=G2, ww=0.45):
    out = []
    R, C = len(LAYOUT), len(LAYOUT[0])
    for r in range(R):
        out.append(line(x0, y0 + r*dy, x0 + (C-1)*dx, y0 + r*dy, wire, ww))
    for k in range(C):
        out.append(line(x0 + k*dx, y0, x0 + k*dx, y0 + (R-1)*dy, wire, ww))
    for r in range(R):
        for k in range(C):
            out.append(glyph(LAYOUT[r][k], x0 + k*dx, y0 + r*dy, c, s))
    return "".join(out)


def card(x, y, w=11, h=7, c=G1, crossed=False):
    """small donor-design card: a 2x3 wire grid with mirror ticks"""
    o = [f'<rect x="{x:.2f}" y="{y:.2f}" width="{w}" height="{h}" rx="0.7" fill="#fff" stroke="{c}" stroke-width="0.45"/>']
    gx0, gx1, gy0, gy1 = x + 2, x + w - 2, y + 2.2, y + h - 2.2
    o += [line(gx0, gy0, gx1, gy0, c, 0.35), line(gx0, gy1, gx1, gy1, c, 0.35)]
    for k in range(4):
        xx = gx0 + k*(gx1 - gx0)/3
        o.append(line(xx, gy0 - 0.9, xx, gy1 + 0.9, c, 0.55))
    if crossed:
        o += [line(x, y, x + w, y + h, INK, 0.5), line(x + w, y, x, y + h, INK, 0.5)]
    return "".join(o)
