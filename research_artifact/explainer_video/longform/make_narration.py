import sys, json
sys.path.insert(0, 'studio')
from narration import CUES, CHAPTERS, VOICE, LANG, SPEED
from timeline import CUE, CH_START, CH_END, TOTAL
from base import CUE_BADGE, BADGE
meta = json.load(open('audio/vo/meta.json'))
wpm = {l.split()[0]: l.split()[-1] for l in open('audio/words.log') if 'inphrase' in l}
W = sum(len(meta[c[0]]['text'].split()) for c in CUES); Dv = sum(meta[c[0]]['dur'] for c in CUES)
out = [f"# NARRATION — Learn2Design longform\n",
       f"Voice: Kokoro-82M `{VOICE}` ({LANG}), speed {SPEED}. One voice throughout. Runtime {TOTAL:.1f} s ({int(TOTAL//60)}:{TOTAL%60:04.1f}).",
       f"{len(CUES)} cues, {W} words, {Dv:.1f} s of speech → **{W/Dv*60:.0f} wpm while speaking** ({W/TOTAL*60:.0f} wpm over the whole film). "
       "The `art.` column is the articulation rate (word onsets inside a phrase, pauses < 0.25 s excluded); it is naturally higher than the speaking rate.",
       "Numbers are spoken naturally (\"minus zero point three\"); exact values are on screen. On-screen badge per cue shows MEASURED / RULE / SCHEMATIC / STANDARD / SIM / OFFICIAL.\n"]
for ch in sorted(CHAPTERS):
    out.append(f"\n## {ch:02d} — {CHAPTERS[ch][1] if isinstance(CHAPTERS[ch], (tuple, list)) else CHAPTERS[ch]}  ({CH_START[ch]:.1f}–{CH_END[ch]:.1f} s)\n")
    out.append("| cue | start–end (s) | text | claims | badge | art. wpm |\n|---|---|---|---|---|---|")
    for cid, c, txt, gap, claims in CUES:
        if c != ch: continue
        s, e, _ = CUE[cid]
        b = CUE_BADGE.get(cid, '')
        out.append(f"| {cid} | {s:.2f}–{e:.2f} | {txt} | {claims or '—'} | {(BADGE.get(b, b)[0] if isinstance(BADGE.get(b, b), tuple) else BADGE.get(b, b)) if b else '—'} | {wpm.get(cid, '')} |")
open('NARRATION.md', 'w').write('\n'.join(out) + '\n')
print('ok', W, round(Dv, 1))
