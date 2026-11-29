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
ZOOM_DIST = 2.4
SHOW_ARCS = False            # restart arcs read as unexplained dotted paths on the poster
ZOOM_DIR = [1.2, 6.8, 1.9]   # steeper than CAM so the basin floor is visible
H3_MM = 78.0                 # panel 3 is shorter: a full-bleed close-up must clear the caption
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
    for k in range(2):
        cfgs.append(dict(CAM, w=PX(PW_MM), h=PX(PH_MM), ss=2, lod=LOPOLY, lines=LINES,
                         fit=dict(mx=0.0, my=0.01, top=0.01), swarm=dict(SW, phase=k + 1)))
    # panel 3: the same scene, camera moved in on the best basin (same view direction)
    tgt = [0.417, -0.05, -0.25]; d = ZOOM_DIR; n = sum(v*v for v in d) ** 0.5
    cfgs.append(dict(cam=[tgt[i] + d[i] / n * ZOOM_DIST for i in range(3)], target=tgt, w=PX(PW_MM), h=PX(H3_MM), ss=2,
                     lod=PATCH, lines=dict(LINESP, borderWidth=6), fit=None, swarm=dict(SW, phase=3)))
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
    for r in (a.get("restarts", []) if SHOW_ARCS else []):
        (x0, y0), (x1, y1) = r["from"], r["to"]
        y0 -= 1.6 * s; y1 -= 1.6 * s
        mx, my = (x0 + x1) / 2, min(y0, y1) - 0.35 * abs(x1 - x0) - 6 * s
        out.append(f'<path d="M{x0:.1f},{y0:.1f} Q{mx:.1f},{my:.1f} {x1:.1f},{y1:.1f}" fill="none" stroke="#555" '
                   f'stroke-width="{0.35*s:.2f}" stroke-dasharray="{1.0*s:.1f},{0.8*s:.1f}"/>')
    return (f'<svg viewBox="0 0 {w} {h}" style="position:absolute;inset:0;width:100%;height:100%">'
            + "".join(out) + "</svg>")


def panel(k):
    data = base64.b64encode((ASSETS / f"fig5_{k}.png").read_bytes()).decode()
    return (f'<div style="position:relative;width:{PW_MM}mm;height:{H3_MM if k == 3 else PH_MM}mm">'
            f'<img src="data:image/png;base64,{data}" style="display:block;width:100%;height:100%'
            + (';border-radius:2.5mm;outline:0.35mm solid #bdbdbd' if k == 3 else '') + f'">{overlay(k)}'
            + '</div>')



if __name__ == "__main__":
    render()
