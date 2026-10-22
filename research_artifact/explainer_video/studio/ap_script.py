"""Approach explainer (~4 min): the script. Beats, voice lines (also burned in as captions, since feeds autoplay muted)
and the timeline; cue timing follows the voice once audio/vo_approach/meta.json exists. Sources per line:
APPROACH_OUTLINE.md. EMBARGO: beat 'after' uses post-competition results; CUT=method leaves it out."""
import json, os

# (beat, cue id, voice tag, line)
CUES = [
    ('detector', 'h1', '', 'In 2015, two black holes collided, and a detector on Earth felt its four-kilometre arms change length by less than a hundredth of a proton.'),
    ('detector', 'h2', '', 'Detectors like that are designed by hand, by experts, over years. Learn2Design asked a simple question: can an algorithm design a better one?'),
    ('interfere', 'd1', '', 'Inside, a laser is split in two, sent down both arms, and recombined.'),
    ('interfere', 'd2', '', 'The returns are set to cancel, so the output is dark. Stretch one arm, and a little light leaks out. That leak is the signal.'),
    ('power', 'w1', '', 'More power makes the leak easier to read: light comes in grains, and more grains jitter less.'),
    ('power', 'w2', '', 'But light also pushes, and more power shakes the mirrors. A trade-off.'),
    ('power', 'w3', '', 'The challenge also caps power: three and a half megawatts on a mirror, two kilowatts through glass, ten milliwatts at the detector. The deepest designs sit right at the first two.'),
    ('cavity', 'v1', '', 'Megawatts come from cavities: two mirrors trap the light, and it builds up. About a hundred watts in, three and a half megawatts stored.'),
    ('cavity', 'v2', '', 'But only if the spacing is tuned just right. Off by a hair, and it is gone.'),
    ('squeeze', 'q1', '', 'Squeezed light is one more knob: quantum noise moved out of the direction you measure.'),
    ('squeeze', 'q2', '', 'Yet in the deepest designs, switching it off changes the loss by at most a thousandth. Freeze the mirrors, and the signal drops a thousandfold or more.'),
    ('squeeze', 'q3', '', 'Their depth comes from mirror motion under radiation pressure, by a mechanism not yet identified.'),
    ('knobs', 'k1', '', 'To a computer, a detector is a box of knobs. How reflective is each mirror? How long is each arm? How much laser power, how much squeezed light?'),
    ('knobs', 'k2', '', 'Altogether, about two hundred knobs. Pick a value for every one of them, and you have one design. Change any knob, and you have another.'),
    ('score', 's1', '', 'Each design goes into a simulator. It predicts how much noise the detector would pick up at every frequency, and compares that with a reference detector.'),
    ('score', 's2', '', 'All of that is boiled down to one number, the loss. Lower is better, and lower is the whole game.'),
    ('landscape', 'l1', '', 'Now turn one knob slowly and watch the loss. It traces a curve, with hills and valleys.'),
    ('landscape', 'l1b', '', 'Turn two knobs, and the curve becomes a landscape. Every point on it is one design, and its height says how good it is.'),
    ('landscape', 'l2', '', "With two hundred knobs we can't draw it anymore. But the picture still holds: good designs sit at the bottom of deep valleys, and our job is to find them."),
    ('trap', 't1', '', 'The classic tool is gradient descent. Think of it as a ball: put it down somewhere, and it rolls downhill, step by step, until it cannot go any lower.'),
    ('trap', 't2', '<sarcastic>', 'Which means it finds the nearest valley. Not the best one. The nearest. A hundred and twenty experiments later, we were still polishing the same valley.'),
    ('trap', 't3', '', 'The deep valleys were somewhere else all along. The ball simply never started anywhere near them.'),
    ('insight', 'i1', '', 'Our measurements said the same thing. The gap to the leaders opened in the first fifteen minutes of a four-hour run, not at the end.'),
    ('insight', 'i2', '', 'Same ball, same rules for rolling. Only the starting point differs, and it decides almost everything. Where the ball starts matters more than how well it walks.'),
    ('library', 'b1', '', 'So instead of starting at random, we start from designs that already worked. Over the challenge we collected eight hundred deep designs, found on two hundred thirty-seven different layouts.'),
    ('library', 'b2', '', 'Think of each one as a recipe, and of a new layout as a new kitchen. The equipment is arranged differently, but a mirror is still a mirror and a laser is still a laser. So the recipe carries over, part by part, and anything it does not know gets a sensible default.'),
    ('library', 'b3', '', 'And here is the connection: those transplanted recipes are our balls. We drop them just like before, but onto a new landscape we have never seen. And because they were good somewhere else, many of them land close to good valleys.'),
    ('audition', 'a1', '<excited>', 'We drop two hundred nineteen of them, all over the new landscape.'),
    ('audition', 'a2', '', 'Then comes a tournament. Each ball rolls just a few steps, and the shallow ones are out. Round one leaves ninety-six. Round two, thirty-two. Round three, sixteen.'),
    ('audition', 'a3', '', 'That costs only a small slice of the budget, and it tells us which starts deserve the rest.'),
    ('commit', 'c1', '', 'At a third of the budget, we stop exploring and commit. The search narrows to the two best lineages, and we reset their momentum, so they start fresh from the best places we know.'),
    ('split', 'x1', '', 'At three quarters, the leader splits in two. The leader keeps its stride: big, confident steps that hop over small ridges.'),
    ('split', 'x1b', '', 'The copy shortens its stride a little with every step. Smaller steps let it settle into the narrowest part of the valley instead of jumping over it.'),
    ('split', 'x2', '<chuckle>', 'And the copy ends deeper in twelve of thirteen runs. By a hair. We will take it.'),
    ('result', 'r1', '', 'Does it work? We tested it on eight layouts it had never seen. Starting from the library and the tournament beat refining a single incumbent design in seven of the eight.'),
    ('after', 'p1', '', 'After the deadline, we rebuilt the core of the simulator: an exact solver, thirteen to twenty-one times faster. Same clock, many more steps for every ball.'),
    ('after', 'p2', '', 'And the recipes travelled further: in all twenty-six frequency bands we tried, the same approach found designs deeper than the best GraviTune design. Preliminary, but twenty-six for twenty-six.'),
    ('recap', 'e1', '', 'So that is the whole idea, in three moves.'),
    ('recap', 'e2', '', 'Drop wide. Keep the deep ones. Then go to the bottom.'),
]
EMBARGOED = {'after'}
# per beat: lead-in, gap between cues, tail, minimum length (s). Scenes with their own clocks set the minimum.
PAD = {'detector': (0.6, 0.6, 0.8, 10), 'interfere': (0.4, 0.5, 0.8, 9), 'power': (0.3, 0.5, 1.0, 12),
       'cavity': (0.3, 0.5, 0.9, 8), 'squeeze': (0.3, 0.5, 1.4, 10), 'knobs': (0.3, 0.5, 1.0, 9), 'score': (0.3, 0.5, 1.2, 9),
       'landscape': (0.3, 0.6, 1.0, 13), 'trap': (0.3, 0.5, 0.8, 12.5), 'insight': (0.3, 0.5, 1.0, 9),
       'library': (0.3, 0.6, 1.2, 12), 'audition': (0.3, 0.5, 1.0, 14.5), 'commit': (0.3, 0, 1.4, 8),
       'split': (1.2, 0.6, 1.0, 14.5), 'result': (0.3, 0, 2.0, 9), 'after': (0.3, 0.6, 1.0, 12),
       'recap': (0.6, 0.6, 3.4, 7)}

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
    """-> (line, fraction of the cue spoken) or ('', 0)."""
    for cid, (t0, dur, line) in CUE_T.items():
        if t0 - 0.1 <= t < t0 + dur + 0.25: return line, min(max((t - t0) / dur, 0.0), 0.999)
    return '', 0.0
