"""Inline paper.css and the page scripts into dist/index.html for single-file publishing.

Data (evidence.json, atlas.json) and media clips stay separate files next to the page.

    .venv/bin/python docs/explainer/interactive-paper/bundle.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIST = HERE / 'dist'


def main():
    html = (HERE / 'index.html').read_text()
    css = (HERE / 'paper.css').read_text()
    html = html.replace('<link rel="stylesheet" href="paper.css">', f'<style>\n{css}</style>')

    def inline(match):
        name = match.group(1)
        return f'<script>\n{(HERE / name).read_text()}</script>'

    html = re.sub(r'<script src="([a-z]+\.js)"></script>', inline, html)
    assert 'src="grid.js"' not in html and 'paper.css' not in html
    DIST.mkdir(exist_ok=True)
    (DIST / 'index.html').write_text(html)
    print(f'wrote {DIST / "index.html"} ({len(html) / 1e3:.0f} kB)')


if __name__ == '__main__':
    main()
