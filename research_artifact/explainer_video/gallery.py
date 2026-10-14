#!/usr/bin/env python3
"""Local gallery of every render (out/blog/index.html): trailers, chapter clips with takeaways, concept loops."""
import os, sys, glob, html
sys.path.insert(0, 'studio')
from narration import CHAPTERS
import cuts

def card(src, title, note, loop=False, poster=None):
    attrs = 'autoplay muted loop playsinline' if loop else 'controls preload="metadata"'
    p = f' poster="{poster}"' if poster else ''
    return (f'<figure><video src="{src}" {attrs}{p}></video><figcaption><b>{html.escape(title)}</b>'
            f'<span>{html.escape(note)}</span><a href="{src}" download>download</a></figcaption></figure>')

def main():
    os.makedirs('out/blog', exist_ok=True)
    tr = [card('../edits/trailer-16x9.mp4', 'Trailer · 16:9', '~63 s, scored'),
          card('../learn2design-lesson-16x9-720p.mp4', 'Full film · 720p', '13 chapters, ~12 min')]
    ch = []
    for f in sorted(glob.glob('out/blog/chapter-*.mp4')):
        n = int(os.path.basename(f).split('-')[1])
        ch.append(card(os.path.basename(f), f'{CHAPTERS[n][0]} · {CHAPTERS[n][1]}', CHAPTERS[n][3]))
    lp = []
    for name in cuts.LOOPS:
        f = f'loop-{name}.mp4'
        if os.path.exists(f'out/blog/{f}'):
            lp.append(card(f, name[3:].replace('-', ' '), f'{cuts.LOOPS[name][2]:.0f} s loop, silent', True, f'loop-{name}.jpg'))
    page = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Learn2Design media</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Instrument+Serif&family=Inter:wght@400;500&family=IBM+Plex+Mono&display=swap" rel="stylesheet">
<style>
:root{{--ink:#0E0E0C;--paper:#ECE6D8;--stone:#9A968B;--hair:#3A3934;--signal:#FF5A26}}
body{{margin:0;background:var(--ink);color:var(--paper);font:16px/1.5 Inter,system-ui,sans-serif}}
main{{max-width:1240px;margin:0 auto;padding:56px 16px 96px}}
h1{{font:400 clamp(44px,7vw,84px)/1 'Instrument Serif',serif;margin:0 0 8px}}
h2{{font:500 13px 'IBM Plex Mono',monospace;letter-spacing:.14em;color:var(--stone);text-transform:uppercase;margin:56px 0 16px;border-top:1px solid var(--hair);padding-top:16px}}
p.lede{{color:var(--stone);max-width:640px;margin:0}}
.grid{{display:grid;gap:24px;grid-template-columns:repeat(auto-fill,minmax(min(100%,360px),1fr))}}
figure{{margin:0}} video{{width:100%;display:block;background:#000;border:1px solid var(--hair)}}
figcaption{{display:flex;flex-direction:column;gap:2px;padding-top:8px}}
figcaption b{{font:400 22px 'Instrument Serif',serif}} figcaption span{{color:var(--stone);font-size:14px}}
figcaption a{{font:12px 'IBM Plex Mono',monospace;color:var(--signal);text-decoration:none;margin-top:4px}}
</style><main><h1>A lesson from zero</h1>
<p class="lede">Learn2Design media kit: trailers, the full explainer split into chapters, and silent concept loops for posts.</p>
<h2>Trailers</h2><div class="grid">{''.join(tr)}</div>
<h2>Chapters</h2><div class="grid">{''.join(ch)}</div>
<h2>Concept loops</h2><div class="grid">{''.join(lp)}</div></main></html>'''
    open('out/blog/index.html', 'w').write(page); print('out/blog/index.html')

if __name__ == '__main__':
    main()
