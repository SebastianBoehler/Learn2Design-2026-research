"""Narration-driven timeline. Per chapter: recap ladder card (silent, ch>1) -> title card with the spoken
question -> content cues -> spoken takeaway (held)."""
import json, os
from narration import CUES, CHAPTERS
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
_META = os.path.join(HERE, '..', 'audio', 'vo', 'meta.json')
def read_time(txt):
    """Caption hold for a silent cut: ~2.7 words/s reading speed plus a settle, never under 2.4 s."""
    return max(2.4, len(txt.split()) / 2.7 + 0.9)
META = json.load(open(_META)) if os.path.exists(_META) else {c[0]: {'dur': read_time(c[2])} for c in CUES}
OPEN = 3.0        # cold-open title before the first card
RECAP = 2.3       # silent ladder card between chapters
LEAD = 0.55       # title card shows this long before the question is spoken
TAIL = 4.2

CUE = {}; CH_START = {}; RECAP_W = {}; TITLE_W = {}; KIND = {}
t = OPEN
prev = None
for i, (cid, ch, txt, gap, claims, kind) in enumerate(CUES):
    KIND[cid] = kind
    if ch != prev:
        CH_START[ch] = t if ch > 1 else 0.0
        if ch > 1:
            RECAP_W[ch] = (t, t + RECAP); t += RECAP
        TITLE_W[ch] = [t, None]; t += LEAD
        prev = ch
    d = META[cid]['dur']
    CUE[cid] = (round(t, 3), round(t + d, 3), ch)
    t += d
    if kind == 'q':
        TITLE_W[ch][1] = t + 0.25
    t += gap
TOTAL = round(t + TAIL, 2)
chs = sorted(CH_START)
CH_END = {c: (CH_START[chs[k + 1]] if k + 1 < len(chs) else TOTAL) for k, c in enumerate(chs)}
ORDER = [c[0] for c in CUES]
CH_CUES = {c: [x[0] for x in CUES if x[1] == c] for c in chs}
def S(cid): return CUE[cid][0]
def E(cid): return CUE[cid][1]
def chapter_at(t):
    c = 1
    for k in chs:
        if t >= CH_START[k]: c = k
    return c
def cue_at(t):
    cur = None
    for cid in ORDER:
        if t >= S(cid) - 0.05: cur = cid
    return cur
def body_start(ch):   # first content cue
    return S([c for c in CH_CUES[ch] if KIND[c] != 'q'][0])
def take_start(ch):
    return S([c for c in CH_CUES[ch] if KIND[c] == 't'][0])

if __name__ == '__main__':
    for c in chs: print(f'ch{c:2d} {CH_START[c]:7.2f} – {CH_END[c]:7.2f}  ({CH_END[c]-CH_START[c]:5.1f}s)  {CHAPTERS[c][1]}')
    print('TOTAL', TOTAL, f'{int(TOTAL//60)}:{TOTAL%60:04.1f}')
