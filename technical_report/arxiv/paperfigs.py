"""Report figures in the A1 poster's look: the poster's SVG generators, resized to the report's text width.

    python3 paperfigs.py        # writes figs/F1-task.pdf ... figs/F7-physics.pdf (+ figs/png previews)

Each figure is one SVG (units mm, as on the poster) printed at the text width TEXTW with labels at PT points,
rendered to PDF by headless Chrome (Playwright, channel "chrome"; Source Sans 3 from Google Fonts) and outlined
with Ghostscript (-dNoOutputFonts) so the arXiv build needs no fonts. Data: figures.py. F6/F7: paperfigs2.py; F8: paperfigs3.py.
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
POSTER = HERE.parents[1] / "docs/talk-20261211/poster/A1"
sys.path[:0] = [str(HERE), str(POSTER)]
import common as C  # noqa: E402
import figs_left, figs2d_a1, figs_right, fig3d_a1  # noqa: E402,F401
import figures as data  # noqa: E402

OUT = HERE / "figs"
TEXTW, PT = 160.0, 9.0            # printed width (mm) and label size (pt)
MODS = [C, figs_left, figs2d_a1, figs_right]
FONTS = ("https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;600;700&display=block")


def set_fs(W, pt=PT):
    """Patch the poster modules' label sizes so text prints at `pt` when a W-mm-wide SVG is set at TEXTW."""
    fs = pt * 25.4 / 72 * W / TEXTW
    for m in MODS:
        m.FS, m.FSS = fs, 0.97 * fs
    C.t.__defaults__ = (fs,) + C.t.__defaults__[1:]
    C.vlabel.__defaults__ = (0.97 * fs,)
    return fs, 0.97 * fs


def body(svg_str):
    """inner markup of a poster svg() string (drops the outer tag and the shared defs)"""
    return svg_str[svg_str.index("</defs>") + 7:svg_str.rindex("</svg>")]


def num(v, nd=3):
    return f"{v:.{nd}f}".replace("-", "−")


# ---------- F1: the task --------------------------------------------------------------------
def f1():
    set_fs(275)
    return C.svg(275, 92, body(figs_left.fig_task()).replace("≤ 3.5 MW per surface", "≤ 3.5 MW per coated surface"))


# ---------- F2: transfer, resonance lock, and the resonance test ----------------------------
def gap_bar(y, W=275):
    """c: share of the generic-to-transferred gap closed by snapping tunings onto resonance (0.68, CI 0.60-0.76)"""
    fs, fss = C.FS, C.FSS
    x0, x1 = 34.0, 262.0
    S = lambda p: x0 + p * (x1 - x0)
    b = [C.t(2, y + 6.5, "c  Snapping generic starts onto resonance closes two thirds of the gap", fs, C.INK, weight=600)]
    y0, y1 = y + 17, y + 24
    b.append(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="#fff"/>')
    b.append(f'<rect x="{x0}" y="{y0}" width="{S(0.68) - x0:.2f}" height="{y1 - y0}" fill="{C.ACCP}"/>')
    b.append(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="none" stroke="{C.INK}" stroke-width="0.35"/>')
    yc = (y0 + y1) / 2
    b.append(C.line(S(0.60), yc, S(0.76), yc, C.INK, 0.45))
    b += [C.line(S(p), yc - 1.4, S(p), yc + 1.4, C.INK, 0.45) for p in (0.60, 0.76)]
    b.append(C.circle(S(0.68), yc, 0.9, C.ACC))
    b.append(C.t(S(0.66), y0 - 2.2, "resonance alone: 68% (95% CI 60–76%)", fss, C.ACC, "end", 700))
    b.append(C.t(x0, y1 + 6.2, "generic start", fss, C.TX, "start", 600))
    b.append(C.t(x1, y1 + 6.2, "transferred start", fss, C.ACC, "end", 600))
    b.append(C.t(S(0.88), y0 - 2.2, "the remaining third", fss, C.TX, "middle"))
    b.append(C.t(x0 - 2.5, yc + 1.8, "gap", fss, C.TX, "end"))
    return "".join(b)


def f2():
    set_fs(275)
    return C.svg(275, 120, body(figs_left.fig_idea()).replace(">same family:<", ">own topology:<") + gap_bar(86))


# ---------- F3: the submitted method ---------------------------------------------------------
def f3():
    fs, _ = set_fs(275)
    figs2d_a1.head = lambda ox, oy, n, name: (figs2d_a1.badge(ox + 3.0, oy + 7.6, n)
                                              + C.t(ox + 10.0, oy + 9.6, name, 1.12 * fs, C.INK, weight=700))
    return C.svg(275, 197, body(figs2d_a1.fig_pipeline()).replace(">same family<", ">own topology<"))


# ---------- F4: official checkpoints + per-topology endpoints ------------------------------
def endpoint_strip(x0, runs, dy=8.0):
    """b: every topology's official 4 h score on panel a's loss axis; ours and the three leaders"""
    fs, fss = C.FS, C.FSS
    Y = lambda v: figs_right.Y(v) + dy
    cols = [("ours", "s_boehler", C.ACC), ("1st", "seament", C.BLU), ("2nd", "asuka", C.BLU2), ("3rd", "wzyfromhust", C.BLU2)]
    b = [C.t(x0 - 4, 6.5, "b  Each topology, 4 h", fs, C.INK, weight=600)]
    y1 = 71.6 + dy
    b.append(C.line(x0, Y(0), x0 + 78, Y(0), "#aaa", 0.4, 'stroke-dasharray="1,1"'))
    b += [C.line(x0, Y(v), x0 + 78, Y(v), C.G4, 0.35) for v in (0.4, -0.4, -0.8)]
    for v, lab in [(0.4, "+0.4"), (0, "0"), (-0.4, "−0.4"), (-0.8, "−0.8")]:
        b.append(C.t(x0 - 1.5, Y(v) + 1.8, lab, fss, C.TX, "end"))
    jit = [-3.2, 1.6, -1.2, 3.4, -2.4, 0.4, 2.6, -0.4, 3.0, -2.0]
    for i, (lab, k, c) in enumerate(cols):
        xc = x0 + 10 + 19 * i
        vals = runs[k]
        b += [C.circle(xc + j, Y(v), 1.0 if k == "s_boehler" else 0.85, c) for v, j in zip(vals, jit)]
        m = sum(vals) / len(vals)
        b.append(C.line(xc - 6, Y(m), xc + 6, Y(m), c, 0.8))
        b.append(C.t(xc, y1 + 7.6, lab, fss, c, "middle", 700 if i < 2 else 400))
    return "".join(b)


def f4():
    W = 362
    set_fs(W)
    _, runs = data.official()
    chart = body(figs_right.fig_chart()).replace("mean loss ↓", "mean loss, lower is deeper")
    a = (C.t(2, 6.5, "a  Official checkpoint means, Round 4", C.FS, C.INK, weight=600)
         + f'<g transform="translate(0,8)">{chart}</g>')
    return C.svg(W, 102, a + endpoint_strip(280, runs))


# ---------- F5: the faster solver ----------------------------------------------------------
def f5():
    set_fs(262)
    return C.svg(262, 36, body(figs_right.fig_gap()).replace(">fast solver −0.549<", ">faster solver −0.549<"))


# ---------- rendering ------------------------------------------------------------------------
def to_print(svg_str):
    """set the svg's CSS size to the printed size; returns (svg, width_mm, height_mm)"""
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg_str)
    W, H = float(m.group(1)), float(m.group(2))
    h = H * TEXTW / W
    s = re.sub(r'style="width:[\d.]+mm;height:[\d.]+mm;', f'style="width:{TEXTW}mm;height:{h:.3f}mm;', svg_str, count=1)
    return s, TEXTW, h


def render(figs):
    from playwright.sync_api import sync_playwright
    from pypdf import PdfReader, PdfWriter
    OUT.mkdir(exist_ok=True)
    (OUT / "png").mkdir(exist_ok=True)
    mm = 72 / 25.4
    with sync_playwright() as p:
        br = p.chromium.launch(channel="chrome")
        pg = br.new_page()
        for name, svg_str in figs.items():
            s, w, h = to_print(svg_str)
            html = (f'<!doctype html><html><head><meta charset="utf-8"><link href="{FONTS}" rel="stylesheet">'
                    f'<style>@page{{size:{w}mm {h + 1:.2f}mm;margin:0}}html,body{{margin:0;background:#fff;font-family:\"Source Sans 3\",Helvetica,Arial,sans-serif}}</style>'
                    f'</head><body>{s}</body></html>')
            src = OUT / f"{name}.html"
            src.write_text(html)
            pg.goto(src.as_uri(), wait_until="networkidle")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(300)
            raw = OUT / f"{name}.raw.pdf"
            pg.pdf(path=str(raw), width=f"{w}mm", height=f"{h + 1:.2f}mm", print_background=True, page_ranges="1",
                   margin=dict(top="0", right="0", bottom="0", left="0"))
            wr = PdfWriter(clone_from=PdfReader(str(raw)))
            pgo = wr.pages[0]; top = float(pgo.mediabox.top)
            for box in (pgo.mediabox, pgo.cropbox, pgo.trimbox):
                box.lower_left = (0, top - h * mm); box.upper_right = (w * mm, top)
            wr.write(str(raw))
            subprocess.run(["gs", "-q", "-o", str(OUT / f"{name}.pdf"), "-sDEVICE=pdfwrite", "-dNoOutputFonts", "-sColorConversionStrategy=RGB",
                            "-dAutoFilterColorImages=false", "-dColorImageFilter=/FlateEncode",
                            "-dDownsampleColorImages=false", str(raw)], check=True)
            raw.unlink(); src.unlink()
            subprocess.run(["pdftoppm", "-png", "-r", "200", "-singlefile", str(OUT / f"{name}.pdf"),
                            str(OUT / "png" / name)], check=True)
            print("rendered", name, f"{w:.0f} x {h:.0f} mm")
        br.close()


def all_figs():
    import paperfigs2
    import paperfigs3
    return {"F1-task": f1(), "F2-transfer": f2(), "F3-method": f3(), "F4-result": f4(), "F5-solver": f5(),
            "F6-coarse": paperfigs2.f6(), "F7-physics": paperfigs2.f7(),
            "F8-bands": paperfigs3.f8()}


if __name__ == "__main__":
    only = sys.argv[1:]
    figs = all_figs()
    render({k: v for k, v in figs.items() if not only or any(k.startswith(o) for o in only)})
