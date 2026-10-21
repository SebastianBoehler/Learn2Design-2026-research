"""Arcade trailer, part 2: the script. Beats, narration and the timeline (cue timing follows the voice when
audio/vo_arcade/meta.json exists, else reading speed). Sources for every number: out/arcade-trailer-sources.md.
EMBARGO: beats 'speed' and 'worlds' use post-competition results under the organizers' SPRIND embargo; the
method-only cut (CUT=method) leaves them out."""
import json, os

# (beat, cue id, voice tag, line)
CUES = [
    ('open', 'v0a', '', 'This is gradient descent. It rolls downhill, into the nearest valley. And stays there.'),
    ('open', 'v0b', '<sarcastic>', 'A hundred and twenty experiments later. Same valley. Very polished. Still shallow.'),
    ('drop', 'v1', '<excited>', 'So we changed the game. Not one ball: two hundred, from a library of designs we had already solved. They land in every valley at once.'),
    ('audition', 'v2', '', 'Then, a tournament. Everyone rolls a few steps, and the shallow ones are out. Three rounds: two hundred nineteen, ninety-six, thirty-two, sixteen.'),
    ('commit', 'v3', '', 'At a third of the budget, we commit. Every valley but the two deepest goes dark, and the two survivors get fresh momentum.'),
    ('split', 'v4a', '', 'At three quarters, the leader splits. The leader keeps its stride and hops the little ridges. The copy slows down and settles into the narrow bottom.'),
    ('split', 'v4b', '<chuckle>', 'The copy wins twelve runs out of thirteen. By a hair. But it wins.'),
    ('speed', 'v5', '<excited>', 'After the deadline, a power-up: an exact solver, thirteen to twenty-one times faster. Same game. Way more moves.'),
    ('worlds', 'v6', '', 'Then the winners went to new worlds: twenty-six frequency bands. In every one, deeper than the best GraviTune design. Preliminary, but twenty-six for twenty-six.'),
    ('end', 'v7', '', 'Drop wide. Keep the deep ones. Then go to the bottom.'),
]
EMBARGOED = {'speed', 'worlds'}
# per beat: seconds before the first cue, gap between cues, tail after the last cue, minimum length
PAD = {'open': (0.5, 1.9, 0.4, 7.0), 'drop': (0.3, 0, 0.5, 6.5), 'audition': (0.3, 0, 0.6, 8.0),
       'commit': (0.3, 0, 0.7, 6.5), 'split': (0.3, 0.4, 0.7, 10.0), 'speed': (0.3, 0, 0.6, 6.0),
       'worlds': (0.3, 0, 0.8, 8.5), 'end': (0.6, 0, 1.8, 4.5)}

def cut():
    return os.environ.get('CUT', 'full')

def vo_meta():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'audio', 'vo_arcade', 'meta.json')
    return json.load(open(p)) if os.path.exists(p) else {}

def build(which=None):
    """-> (beats: [(beat, t0, t1)], cues: {cid: (t0, dur)}, total)."""
    which = which or cut(); meta = vo_meta()
    beats, cues, t = [], {}, 0.0
    order = [b for b in PAD if not (which == 'method' and b in EMBARGOED)]
    for b in order:
        lead, gap, tail, mn = PAD[b]; t0 = t; tc = t + lead
        for beat, cid, _, line in CUES:
            if beat != b: continue
            dur = meta[cid].get('dur_fast', meta[cid]['dur']) if cid in meta else len(line.split()) / 3.0
            cues[cid] = (tc, dur); tc += dur + gap
        t1 = max(t0 + mn, tc - gap + tail)
        beats.append((b, t0, t1)); t = t1
    return beats, cues, t

BEATS, CUE_T, TOTAL = build()

def beat_at(t):
    for b, t0, t1 in BEATS:
        if t0 <= t < t1: return b, t - t0, t1 - t0
    b, t0, t1 = BEATS[-1]; return b, t - t0, t1 - t0

def cue_start(cid):
    return CUE_T[cid][0]
