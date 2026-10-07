"""Narration-driven timeline. Cue starts derive from measured VO clip durations.
Chapter cards sit in the gap before each chapter's first cue."""
import json, os
from narration import CUES, CHAPTERS
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
META = json.load(open(os.path.join(HERE, '..', 'audio', 'vo', 'meta.json')))
OPEN = 2.6        # cold-open title before first cue
CARD = 2.3        # chapter card time (replaces the gap before a chapter)
TAIL = 3.6        # end card after last cue

CUE = {}          # id -> (start, end, chapter)
CH_START = {}     # chapter -> card start
t = OPEN
CH_START[1] = 0.0
prev_ch = 1
for i, (cid, ch, txt, gap, claims) in enumerate(CUES):
    if ch != prev_ch:
        CH_START[ch] = t
        t += CARD
        prev_ch = ch
    d = META[cid]['dur']
    CUE[cid] = (round(t, 3), round(t + d, 3), ch)
    t += d
    nxt = CUES[i + 1][1] if i + 1 < len(CUES) else None
    if nxt is not None and nxt != ch:
        t += 0.5          # short breath, then the card
    elif nxt is not None:
        t += gap
TOTAL = round(t + TAIL, 2)
CH_END = {}
chs = sorted(CH_START)
for k, c in enumerate(chs):
    CH_END[c] = CH_START[chs[k + 1]] if k + 1 < len(chs) else TOTAL

def S(cid): return CUE[cid][0]
def E(cid): return CUE[cid][1]
def chapter_at(t):
    c = 1
    for k in chs:
        if t >= CH_START[k]: c = k
    return c

if __name__ == '__main__':
    for c in chs: print(f'ch{c} {CH_START[c]:7.2f} – {CH_END[c]:7.2f}  ({CH_END[c]-CH_START[c]:5.1f}s)  {CHAPTERS[c][1]}')
    print('TOTAL', TOTAL, f'{int(TOTAL//60)}:{TOTAL%60:04.1f}')
