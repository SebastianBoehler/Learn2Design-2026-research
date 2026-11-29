"""Figure 5: three low-poly landscape panels (Start / Stop / Full-grid checks).

Renders each panel with three.js in headless Chromium (Playwright) to a PNG at 600 dpi print size
and writes the 2D anchors (stopped balls, restart arcs) to JSON. `overlay()` turns those anchors
into a vector SVG layer drawn on top of the PNG in the poster.

    python3 fig3d_a1.py          # writes assets/fig5_{1,2,3}.png and assets/fig5_anchors.json
"""
import base64, json, pathlib, random

HERE = pathlib.Path(__file__).parent
ASSETS = HERE / "assets"
THREE = "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js"
PW_MM, PH_MM = 86.0, 86.0          # one panel at print size
DPI = 600
PX = lambda mm: round(mm / 25.4 * DPI / 2)  # CSS px; renderer pixel ratio 2 doubles it
CAM = dict(cam=[2.3, 6.8, 2.9], target=[0, -0.2, 0])
LOPOLY = dict(levels=[12])
PATCH = dict(levels=[12, 60], patches=[dict(l=1, i0=3, i1=5, j0=7, j1=9)])
LINES = dict(alpha=[0.68, 0, 0, 0], width=1.6)
LINESP = dict(LINES, alpha=[0.68, 0.6, 0, 0], borderWidth=9, borderLevel=1)


def donor_starts(seed=4):
    """clustered starts where solved designs land, plus a few random ones"""
    r = random.Random(seed); out = []
    for (cx, cz, n) in [(0.22, -0.05, 6), (-0.35, 0.6, 6), (-0.5, -0.5, 6), (0.7, 0.25, 5)]:
        out += [[cx + r.gauss(0, 0.07), cz + r.gauss(0, 0.07)] for _ in range(n)]
    return out + [[r.uniform(-0.9, 0.9), r.uniform(-0.9, 0.9)] for _ in range(4)]


SW = dict(starts=donor_starts(), stopFrac=0.5, restart=3, steps1=10, steps2=25, steps3=0,
          follow=120, tube=0.006, r=0.042,
          bestNear=[0.35, -0.2], pin=0)  # the approved preview restarts next to the central (deepest) basin


def page_html():
    js = (HERE / "scene.js").read_text()
    return (f'<!doctype html><html><head><script type="importmap">{{"imports":{{"three":"{THREE}"}}}}</script>'
            f'</head><body style="margin:0;background:transparent"><script type="module">{js}</script></body></html>')


def render():
    from playwright.sync_api import sync_playwright
    cfgs = []
    for k in range(3):
        cfgs.append(dict(CAM, w=PX(PW_MM), h=PX(PH_MM), ss=2, lod=PATCH if k == 2 else LOPOLY,
                         lines=LINESP if k == 2 else LINES, fit=dict(mx=0.0, my=0.01, top=0.01),
                         swarm=dict(SW, phase=k + 1)))
    anchors = {}
    with sync_playwright() as p:
        br = p.chromium.launch(channel="chrome", args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = br.new_page()
        pg.set_content(page_html())
        pg.wait_for_function("window.ready === true", timeout=60000)
        for k, cfg in enumerate(cfgs):
            res = pg.evaluate("cfg => window.renderPanel(cfg)", cfg)
            (ASSETS / f"fig5_{k+1}.png").write_bytes(base64.b64decode(res["img"].split(",", 1)[1]))
            anchors[k + 1] = dict(res["anchors"], w=cfg["w"], h=cfg["h"])
            print("rendered panel", k + 1)
        tgt = [0.417, -0.05, -0.21]; d = [2.3, 6.8, 2.9]; n = sum(v*v for v in d) ** 0.5
        cam = [tgt[i] + d[i] / n * 1.9 for i in range(3)]
        icfg = dict(cam=cam, target=tgt, w=PX(40), h=PX(40), ss=2, lod=PATCH, lines=dict(LINESP, width=1.3, borderWidth=5),
                    fit=None, swarm=dict(SW, phase=3))
        res = pg.evaluate("cfg => window.renderPanel(cfg)", icfg)
        (ASSETS / "fig5_zoom.png").write_bytes(base64.b64decode(res["img"].split(",", 1)[1])); print("rendered zoom")
        br.close()
    (ASSETS / "fig5_anchors.json").write_text(json.dumps(anchors))


def overlay(k):
    """vector marks for panel k: x on stopped balls, dashed arcs for restarts next to the best"""
    a = json.loads((ASSETS / "fig5_anchors.json").read_text())[str(k)]
    w, h = a["w"], a["h"]; s = w / PW_MM   # px per mm
    out = []
    for b in a.get("balls", []):
        if b["st"] == "stop":
            x, y = b["p"]; d = 1.1 * s
            out.append(f'<path d="M{x-d:.1f},{y-d:.1f}L{x+d:.1f},{y+d:.1f}M{x-d:.1f},{y+d:.1f}L{x+d:.1f},{y-d:.1f}" '
                       f'stroke="#555" stroke-width="{0.45*s:.2f}" fill="none"/>')
    for r in a.get("restarts", []):
        (x0, y0), (x1, y1) = r["from"], r["to"]
        y0 -= 1.6 * s; y1 -= 1.6 * s
        mx, my = (x0 + x1) / 2, min(y0, y1) - 0.35 * abs(x1 - x0) - 6 * s
        out.append(f'<path d="M{x0:.1f},{y0:.1f} Q{mx:.1f},{my:.1f} {x1:.1f},{y1:.1f}" fill="none" stroke="#555" '
                   f'stroke-width="{0.35*s:.2f}" stroke-dasharray="{1.0*s:.1f},{0.8*s:.1f}"/>')
    return (f'<svg viewBox="0 0 {w} {h}" style="position:absolute;inset:0;width:100%;height:100%">'
            + "".join(out) + "</svg>")


def panel(k):
    data = base64.b64encode((ASSETS / f"fig5_{k}.png").read_bytes()).decode()
    return (f'<div style="position:relative;width:{PW_MM}mm;height:{PH_MM}mm">'
            f'<img src="data:image/png;base64,{data}" style="display:block;width:100%;height:100%">{overlay(k)}'
            + (zoom_inset() if k == 3 else "") + '</div>')


def zoom_inset(cx=69.5, cy=16.5, d=31.0):
    """panel 3: magnified full-grid patch (5x finer facets = 50 vs 10 frequencies), linked to the patch"""
    zi = base64.b64encode((ASSETS / "fig5_zoom.png").read_bytes()).decode()
    a = json.loads((ASSETS / "fig5_anchors.json").read_text())["3"]
    bx, by = [v / (a["w"] / PW_MM) for v in next(b["p"] for b in a["balls"] if b["st"] == "best")]
    bx, by = bx + 10.0, by - 15.2   # link to the patch's upper rim, not across it to the ball
    import math
    ang = math.atan2(by - cy, bx - cx); ex, ey = cx + d/2*math.cos(ang), cy + d/2*math.sin(ang)
    return (f'<svg viewBox="0 0 {PW_MM} {PH_MM}" style="position:absolute;inset:0;width:100%;height:100%;overflow:visible">'
            f'<line x1="{ex:.2f}" y1="{ey:.2f}" x2="{bx:.2f}" y2="{by:.2f}" stroke="#A51E37" stroke-width="0.45"/></svg>'
            f'<img src="data:image/png;base64,{zi}" style="position:absolute;left:{cx - d/2}mm;top:{cy - d/2}mm;width:{d}mm;height:{d}mm;'
            f'border-radius:50%;object-fit:cover;background:#fff;box-sizing:border-box;border:0.6mm solid #A51E37;'
            f'box-shadow:0 0 0 1.2mm #f0f0f0">')


if __name__ == "__main__":
    render()
