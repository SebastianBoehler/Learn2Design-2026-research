"""Approach explainer (~3 min): the script. Beats, voice lines (also burned in as captions, since feeds autoplay muted)
and the timeline; cue timing follows the voice once audio/vo_approach/meta.json exists. Sources per line:
APPROACH_OUTLINE.md. EMBARGO: beat 'after' uses post-competition results; CUT=method leaves it out."""
import json, os

# (beat, cue id, voice tag, line)
CUES = [
    ('detector', 'h1', '', 'In 2015, two black holes collided, and a detector on Earth felt its four-kilometre arms change length by less than a hundredth of a proton.'),
    ('detector', 'h2', '', 'Detectors like that are designed by hand. Learn2Design asked: can an algorithm design a better one?'),
    ('knobs', 'k1', '', 'To a computer, a detector is a box of knobs. Every mirror, every arm length, every laser setting.'),
    ('knobs', 'k2', '', 'About two hundred knobs. One setting of all of them is one design.'),
    ('score', 's1', '', 'A simulator listens to each design and returns one number: how much noise it lets through, compared with a reference. Lower is better.'),
    ('landscape', 'l1', '', 'Turn one knob, and that number traces a curve. Turn two, and it becomes a landscape.'),
    ('landscape', 'l2', '', "With two hundred knobs we can't draw it, but the picture holds: good designs sit in deep valleys."),
    ('trap', 't1', '', 'The classic tool is gradient descent. Put a ball down, and let it roll downhill.'),
    ('trap', 't2', '<sarcastic>', 'It finds the nearest valley. A hundred and twenty experiments later: same valley.'),
    ('trap', 't3', '', 'The deep valleys were somewhere else all along.'),
    ('insight', 'i1', '', 'Our measurements said the same. The gap to the leaders opened in the first fifteen minutes of a four-hour run.'),
    ('insight', 'i2', '', 'Where the ball starts matters more than how well it walks.'),
    ('library', 'b1', '', 'So we start from designs that already worked: eight hundred deep designs, from two hundred thirty-seven earlier layouts.'),
    ('library', 'b2', '', 'Any of them can be transplanted onto a new layout, part by part. A recipe, cooked in a new kitchen.'),
    ('audition', 'a1', '<excited>', 'Then we drop them. Two hundred nineteen starts, all over the map.'),
    ('audition', 'a2', '', 'Each rolls a few steps, and the shallow ones are out. Three rounds: ninety-six, thirty-two, sixteen.'),
    ('commit', 'c1', '', 'At a third of the budget, we commit. The search narrows to the two best lineages, and they get fresh momentum.'),
    ('split', 'x1', '', 'At three quarters, the leader splits. The leader keeps its stride. The copy shortens it, step by step.'),
    ('split', 'x2', '<chuckle>', 'The copy ends deeper in twelve of thirteen runs. By a hair. We will take it.'),
    ('result', 'r1', '', 'Does it work? On eight layouts it had never seen, starting from the library beat refining one incumbent in seven of eight.'),
    ('after', 'p1', '', 'After the deadline, we rebuilt the simulator core: an exact solver, thirteen to twenty-one times faster.'),
    ('after', 'p2', '', 'And the same recipe found deeper designs than the best GraviTune design in all twenty-six frequency bands. Preliminary, but twenty-six for twenty-six.'),
    ('recap', 'e1', '', 'Drop wide. Keep the deep ones. Then go to the bottom.'),
]
EMBARGOED = {'after'}
# per beat: lead-in, gap between cues, tail, minimum length (s). Scenes with their own clocks set the minimum.
PAD = {'detector': (0.8, 0.8, 1.0, 10), 'knobs': (0.4, 0.7, 1.2, 9), 'score': (0.4, 0, 1.6, 9),
       'landscape': (0.4, 0.9, 1.2, 13), 'trap': (0.4, 0.7, 1.0, 12.5), 'insight': (0.4, 0.8, 1.2, 9),
       'library': (0.4, 0.8, 1.2, 12), 'audition': (0.4, 0.8, 1.2, 14.5), 'commit': (0.4, 0, 1.6, 8),
       'split': (1.4, 0.9, 1.2, 14.5), 'result': (0.4, 0, 2.2, 9), 'after': (0.4, 0.8, 1.2, 12),
       'recap': (0.6, 0, 3.4, 7)}

def cut(): return os.environ.get('CUT', 'full')

def vo_meta():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'audio', 'vo_approach', 'meta.json')
    return json.load(open(p)) if os.path.exists(p) else {}

def build(which=None):
    """-> (beats [(beat, t0, t1)], cues {cid: (t0, dur, line)}, total)."""
    which = which or cut(); meta = vo_meta(); beats, cues, t = [], {}, 0.0
    for b in [b for b in PAD if not (which == 'method' and b in EMBARGOED)]:
        lead, gap, tail, mn = PAD[b]; t0 = t; tc = t + lead
        for beat, cid, _, line in CUES:
            if beat != b: continue
            dur = meta[cid].get('dur_fast', meta[cid]['dur']) if cid in meta else len(line.split()) / 3.0
            cues[cid] = (tc, dur, line); tc += dur + gap
        t1 = max(t0 + mn, tc - gap + tail); beats.append((b, t0, t1)); t = t1
    return beats, cues, t

BEATS, CUE_T, TOTAL = build()

def beat_at(t):
    for b, t0, t1 in BEATS:
        if t0 <= t < t1: return b, t - t0, t1 - t0, t0
    b, t0, t1 = BEATS[-1]; return b, t - t0, t1 - t0, t0

def local(cid, beat_t0):
    """Cue start in beat-local seconds (large if the cue is not in this cut)."""
    return CUE_T[cid][0] - beat_t0 if cid in CUE_T else 99.0

def caption_at(t):
    for cid, (t0, dur, line) in CUE_T.items():
        if t0 - 0.1 <= t < t0 + dur + 0.25: return line
    return ''
