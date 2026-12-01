"""Build the A1 poster: poster.html -> poster.pdf (610 x 850 mm), poster.png (~2400 px), test-print-A4-34pct.pdf.

    python3 fig3d_a1.py   # only when the 3D panels change (writes assets/fig5_*.png)
    python3 build.py

Needs Google Chrome (Playwright channel "chrome"), pdftoppm, pypdf, qrcode. Fonts come from Google Fonts.
"""
import base64, io, pathlib, subprocess
import qrcode, qrcode.image.svg
import figs_left, figs2d_a1, figs_right, fig3d_a1, fig_uifo

HERE = pathlib.Path(__file__).parent
A = HERE / "assets"

# positions (mm) measured on the approved preview; see README.md
POS = dict(H1=90, H1TOP=15.0, SUBTOP=79.1, BYTOP=97.0, UNIX=438, UNIY=15.5, UNIW=150,
           S1=117.3, S2=327.0, S3=480.6, S5=301.1, T1CAP=558.0, S6=601.0,
           EUROY=811.2, FOOTY=813.5, PHY=807.0, WHOY=810.8, QRY=807.0, LIY=816.3, GHY=808.6)
POS.update(S6R=POS["S6"] + 20.3, S6F=POS["S6"] + 24.6, S6C=POS["S6"] + 63.2)
POS.update(WR=POS["S6C"] + 25.0)
POS.update(WY=POS["WR"] + 4.0)
POS.update(MY=POS["WY"] + 36.5)
POS.update(MYF=POS["MY"] + 1.0, MYC=POS["MY"] + 45.5)


def uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def qr(url, mm=29):
    img = qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage, border=0)
    buf = io.BytesIO(); img.save(buf)
    s = buf.getvalue().decode()
    return s[s.index("<svg"):].replace("<svg ", f'<svg style="width:{mm}mm;height:{mm}mm;display:block" ', 1)


def fig5():
    heads = [("Start", "at solved designs"), ("Stop", "the ones stuck high"), ("Full-grid checks", "for the best")]
    out = []
    for k, (t1, t2) in enumerate(heads):
        x = 318 + k*88.9
        out.append(f'<div class="a h5" style="left:{x:.1f}mm;top:327.6mm"><span class="k" style="top:0.5mm">{k+1}</span>'
                   f'<div class="t1" style="padding-left:10.1mm">{t1}</div><div class="t2" style="padding-left:10.1mm">{t2}</div></div>')
        out.append(f'<div class="a" style="left:{x - 1.0:.1f}mm;top:348mm">{fig3d_a1.panel(k + 1)}</div>')
    return "".join(out)


def html():
    s = (HERE / "template.html").read_text()
    rep = {k: str(v) for k, v in POS.items()}
    rep.update(FIG_TASK=figs_left.fig_task(), FIG_IDEA=figs_left.fig_idea(), FIG_PIPE=figs2d_a1.fig_pipeline(),
               FIG_CHART=figs_right.fig_chart(), FIG_GAP=figs_right.fig_gap(), FIG5=fig5(), FIG_DEEP=fig_uifo.fig_deep()[0],
               QR_LI=qr("https://linkedin.com/in/sebastianboehler"), QR_GH=qr("https://github.com/SebastianBoehler/Learn2Design-2026-research"),
               
               LOGO_UNI=uri(A / "university-tuebingen.svg", "image/svg+xml"),
               LOGO_AIC=uri(A / "tuebingen-ai-center.svg", "image/svg+xml"),
               LOGO_EURO=uri(A / "eurohpc-ju.svg", "image/svg+xml"), PHOTO=uri(A / "photo.jpeg", "image/jpeg"))
    for k in sorted(rep, key=len, reverse=True):
        s = s.replace("{{" + k + "}}", rep[k])
    assert "{{" not in s, s[s.index("{{"):s.index("{{") + 40]
    return s


def render(page_html):
    from playwright.sync_api import sync_playwright
    out = HERE / "poster.html"; out.write_text(page_html)
    with sync_playwright() as p:
        br = p.chromium.launch(channel="chrome")
        pg = br.new_page(viewport=dict(width=2306, height=3213))
        pg.goto(out.as_uri(), wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(500)
        pg.pdf(path=str(HERE / "poster.pdf"), width="610mm", height="850mm", print_background=True,
               margin=dict(top="0", right="0", bottom="0", left="0"))
        br.close()
    trim_to_spec()
    subprocess.run(["pdftoppm", "-png", "-singlefile", "-scale-to-x", "2400", "-scale-to-y", "-1",
                    str(HERE / "poster.pdf"), str(HERE / "poster")], check=True)


def trim_to_spec():
    """Chrome rounds the page to whole CSS px (610.3 mm); crop the white excess so the box is exactly 610 x 850 mm."""
    from pypdf import PdfReader, PdfWriter
    mm = 72/25.4
    wr = PdfWriter(clone_from=PdfReader(str(HERE / "poster.pdf")))
    pg = wr.pages[0]; top = float(pg.mediabox.top)
    for box in (pg.mediabox, pg.cropbox, pg.trimbox):
        box.lower_left = (0, top - 850*mm); box.upper_right = (610*mm, top)
    wr.write(str(HERE / "poster.pdf"))


def test_print(scale=0.34):
    from pypdf import PdfReader, PdfWriter, Transformation, PageObject
    src = PdfReader(str(HERE / "poster.pdf")).pages[0]
    mm = 72/25.4
    a4 = PageObject.create_blank_page(width=210*mm, height=297*mm)
    w, h = float(src.mediabox.width)*scale, float(src.mediabox.height)*scale
    x0, y0 = float(src.mediabox.left)*scale, float(src.mediabox.bottom)*scale
    a4.merge_transformed_page(src, Transformation().scale(scale).translate((210*mm - w)/2 - x0, (297*mm - h)/2 - y0))
    wr = PdfWriter(); wr.add_page(a4); wr.write(str(HERE / "test-print-A4-34pct.pdf"))


if __name__ == "__main__":
    render(html())
    test_print()
    print("built poster.pdf, poster.png, test-print-A4-34pct.pdf")
