"""Render the layout-E deck (slides.py) to PDF (vector, end states) and PPTX (one PNG per slide, identical to the PDF, + notes).

Run: python3 docs/talk-20261211/workshop-presentation/build.py [slide numbers to preview]
  -> workshop-presentation/out/Learn2Design-Presentation-Sebastian-Boehler.{pdf,pptx}, out/png/NN.png
Dec 10: the owner presents static end states (PDF), so no GIFs. ANIMATE=1 in the environment brings back GIF overlays
in the PPTX (out/gif/NN.gif, play once and hold the end frame, PICKS.md).
"""
import os
import importlib
import io
import sys
from pathlib import Path

from PIL import Image

ANIMATE = os.environ.get("ANIMATE") == "1"
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
EXPL = HERE / "lib"
sys.path[:0] = [str(HERE), str(EXPL)]
from base import BASE, FONTS  # noqa: E402
from scenes import JS_SEEK, JS_SETUP  # noqa: E402
from slides import deck  # noqa: E402
from styles_side import VARIANTS, css  # noqa: E402

OUT = HERE / "out"
TITLE = "How we approached<br>Learn2Design 2026"
SUB = "Searching for better gravitational-wave detectors, what we learned after the deadline, and the tools we built for coding agents"
FPS, PAD = 15, 24
EXTRA = (".M svg{overflow:visible}.cap{font-size:30px;color:#4B5563;margin:0}.M{padding-right:72px}"
         "section::after{z-index:2}sup{font-size:0.6em}"
         ".ft{position:absolute;left:768px;bottom:52px;margin:0;font-size:28px;color:#9CA3AF}")


def explainers():
    xs = {}
    for f in sorted(EXPL.glob("scenes_*.py")):
        for x in importlib.import_module(f.stem).EXPLAINERS:
            xs[x["id"]] = x
    return xs


ASSETS = HERE / "assets"
FOOTER = "Sebastian Böhler · Learn2Design, NeurIPS 2026 · 11 Dec 2026"


def logo(name, h):
    import base64
    f = ASSETS / name
    mime = "image/svg+xml" if f.suffix == ".svg" else "image/png"
    return f'<img src="data:{mime};base64,{base64.b64encode(f.read_bytes()).decode()}" style="height:{h}px;width:auto">'


def panel(s):
    ctx = f'<p>{s["context"]}</p>' if s.get("context") else ""
    big = f'<p class="big">{s["big"]}</p><p>{s.get("biglabel", "")}</p>' if s.get("big") else ""
    return f'<div class="S"><h2>{s["claim"]}</h2>{ctx}{big}</div>'


def section(s, n):
    if s.get("kind") == "cover":
        return (f'<section data-n=""><div class="S" style="justify-content:flex-end"><p style="color:#111827;font-weight:600">Sebastian Böhler</p>'
                f'<p>Master’s student<br>University of Tübingen</p><p style="margin-top:24px">Learn2Design 2026<br>NeurIPS Sydney · 11 Dec 2026</p></div>'
                f'<div class="M"><h1>{TITLE}</h1><p style="font-size:40px;line-height:1.3;color:#111827;max-width:1050px">{SUB}</p>'
                f'<div style="position:absolute;left:768px;right:96px;bottom:72px;display:flex;align-items:center;justify-content:space-between">'
                f'{logo("university-tuebingen.svg", 84)}{logo("tuebingen-ai-center.svg", 92)}{logo("neurips.png", 104)}</div></div></section>')
    cap = f'<p class="cap">{s["caption"]}</p>' if s.get("caption") else ""
    return f'<section data-n="{n}">{panel(s)}<div class="M">{s["main"]}{cap}</div><p class="ft">{s.get("cite") or FOOTER}</p></section>'


def resolve(S, xs):
    for s in S:
        if "anim" in s:
            x = xs[s["anim"]]
            for k in ("claim", "context", "big", "biglabel", "caption"):
                s.setdefault(k, x.get(k))
            s["main"] = x["main"]
    return S


def main(only):
    xs = explainers()
    S = resolve(deck(), xs)
    style = BASE + css(VARIANTS[0]) + EXTRA
    head = f"<html><head><meta charset='utf-8'>{FONTS}<style>{style}</style></head><body>"
    for d in ("png", "gif"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    pages, plan = [], []
    with sync_playwright() as p:
        br = p.chromium.launch(channel="chrome")
        pg = br.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)
        for n, s in enumerate(S, 1):
            if only and n not in only:
                continue
            pg.set_content(head + section(s, n) + "</body></html>")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(300)
            png, gif, box = OUT / f"png/{n:02d}.png", None, None
            if "anim" in s:
                x = xs[s["anim"]]
                pg.evaluate(JS_SETUP, [x.get("sel", ".M svg"), x["js"], False])
                pg.evaluate(JS_SEEK, x["dur"] * 1000)
                pages.append(pg.evaluate("() => document.querySelector('section').outerHTML"))
                loc = pg.locator("section .M svg").first
                bb = loc.bounding_box()
                x0, y0 = max(0, bb["x"] - PAD), max(0, bb["y"] - PAD)
                box = (x0, y0, min(1920, bb["x"] + bb["width"] + PAD) - x0, min(1080, bb["y"] + bb["height"] + PAD) - y0)
                pg.screenshot(path=str(png))  # end state: identical to the PDF page
            if "anim" in s and ANIMATE:
                frames = []
                for i in range(int(x["dur"] * FPS) + 1):
                    pg.evaluate(JS_SEEK, i * 1000 / FPS)
                    frames.append(Image.open(io.BytesIO(pg.screenshot(clip=dict(x=box[0], y=box[1], width=box[2], height=box[3]), scale="css"))).convert("RGB"))
                pal = frames[-1].quantize(colors=128, method=Image.Quantize.MEDIANCUT)
                pv = pal.getpalette()
                pal.putpalette([255 if all(c >= 246 for c in pv[i - i % 3:i - i % 3 + 3]) else v for i, v in enumerate(pv)])
                fq = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
                gif = OUT / f"gif/{n:02d}.gif"
                fq[0].save(gif, save_all=True, append_images=fq[1:], duration=[1000 // FPS] * (len(fq) - 1) + [60000], optimize=False, disposal=1)
            if "anim" not in s:
                pages.append(pg.evaluate("() => document.querySelector('section').outerHTML"))
                pg.screenshot(path=str(png))
            plan.append(dict(png=png, gif=gif, box=box, notes=s.get("notes", "")))
            print(f"{n:02d} {s.get('anim', s.get('claim', 'cover'))[:60]}", flush=True)
        if not only:
            pg.set_content(head + "".join(f'<div class="pg">{h}</div>' for h in pages) + "</body></html>")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(1500)
            pg.pdf(path=str(OUT / "Learn2Design-Presentation-Sebastian-Boehler.pdf"), width="1920px", height="1080px", print_background=True,
                   margin=dict(top="0", right="0", bottom="0", left="0"))
        br.close()
    if not only:
        pptx(plan)


def pptx(plan):
    from pptx import Presentation
    from pptx.util import Emu
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    px = 12192000 / 1920
    for d in plan:
        s = prs.slides.add_slide(prs.slide_layouts[6])
        s.shapes.add_picture(str(d["png"]), 0, 0, prs.slide_width, prs.slide_height)
        if d["gif"]:
            x, y, w, h = d["box"]
            s.shapes.add_picture(str(d["gif"]), Emu(int(x * px)), Emu(int(y * px)), Emu(int(w * px)), Emu(int(h * px)))
        if d["notes"]:
            s.notes_slide.notes_text_frame.text = d["notes"]
    prs.save(str(OUT / "Learn2Design-Presentation-Sebastian-Boehler.pptx"))
    print("pptx", len(plan), "slides")


if __name__ == "__main__":
    main({int(a) for a in sys.argv[1:]})
