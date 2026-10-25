"""Ruggedness dial (~2.5 min, confidential): the script. Voice lines double as captions; cue timing follows the voice
once audio/vo_rugged/meta.json exists (arcade_tts.py --script rg_script --out audio/vo_rugged).
The landscape is a schematic toy (rg_land.py). Measured numbers (beat 'dial'): post-competition testbeds, see
out/ruggedness-sources.md. EMBARGO: nothing here may be posted before the organizers lift it."""
import json, os

# (beat, cue id, voice tag, line)
CUES = [
    ('bowl', 'r1', '', 'Some problems are kind. Picture a salad bowl: drop a marble anywhere, and it rolls to the same bottom. Gradient descent is that marble, and here the start does not matter.'),
    ('bowl', 'r2', '', 'Others look like an egg carton with a few deep, narrow holes punched in. The marble stops in whichever cup it lands near, and the start decides. What turns a bowl into an egg carton?'),
    ('waves', 'w1', '', 'First, waves. A phase enters as e to the i phi, a point going round a circle. Turn a length knob, and the light cycles in and out of step, again and again.'),
    ('waves', 'w2', '', 'Each return into step is a resonance, and a valley. One cavity gives a row of them, like the teeth of a comb. Couple two cavities, and the rows multiply into a grid.'),
    ('sharp', 's1', '', 'Second, sharpness. In a high-finesse cavity, light bounces thousands of times and only builds up when the length is almost exactly right. The valleys get deep, and knife-edge narrow.'),
    ('sharp', 's2', '', 'Our deepest designs tolerate about three femtometres, roughly two proton widths. For a marble dropped at random, that is a very small hole.'),
    ('walls', 'c1', '', 'Third, hard limits. The challenge caps the power on every mirror, so whole regions of the map are fenced off.'),
    ('walls', 'c2', '', 'What is left are feasible islands. A gradient only feels the local slope, so a marble never learns about the better island across the fence. A great restaurant, across a motorway with no bridge.'),
    ('switch', 'd1', '', 'Fourth, hidden switches. A mirror can act as a wall, or be practically open. A mass can be light and swing, or heavy and stay put.'),
    ('switch', 'd2', '', 'Each pattern of switches is its own family of valleys, fenced by ridges where the in-between settings work badly. And a gradient will never flip a switch for you.'),
    ('over', 'o1', '', 'Fifth, one that pushes the other way: overparameterisation. Neural networks have millions of knobs, and training them usually works.'),
    ('over', 'o2', '', 'A wall in one direction is rarely a wall in all of them, so valleys join up. More parameters can make a landscape easier, not harder.'),
    ('sym', 'y1', '', 'Sixth, symmetry. Swap two identical arms, and it is the same detector, so every good valley has a mirror twin.'),
    ('sym', 'y2', '', 'Either twin is just as good. Symmetry inflates the count, not the difficulty.'),
    ('dial', 'm1', '', 'So, a number for ruggedness: drop many random starts, run descent, and count the share that reaches the best basin. We measured six problems.'),
    ('dial', 'm2', '', 'A photonic demultiplexer at twenty nanometres, twenty-five thousand smoothed pixels: every start succeeds.'),
    ('dial', 'm3', '', 'Quantum-optics graphs: eighty-four percent. The demultiplexer on a coarser forty nanometre grid: eighty-two. esQueranto quantum light: about half.'),
    ('dial', 'm4', '', 'A synthetic market: two percent. Interferometers: in two hours, essentially no cold start reached the deep basin.'),
    ('dial', 'm5', '', 'That is the full egg carton: waves, knife-edge resonances, fences and switches, with too few parameters to route around them. Donors helped decisively, and no breadth trick, not homotopy, not wider auditions, not deflation, replaced them.'),
    ('twist', 'x1', '', 'Now the twist. The graphs and the coarse demultiplexer sit at almost the same spot on the dial. Donors helped the demultiplexer, on the benchmark grid, but not the graphs.'),
    ('twist', 'x2', '', 'So the dial alone does not predict when donors help. What matters is shared structure: whether a good valley in one problem sits near a good valley in the next.'),
    ('twist', 'x3', '', 'Ruggedness tells you the start matters. Shared structure tells you whether someone can hand you a good one.'),
]
# per beat: lead-in, gap between cues, tail, minimum length (s)
PAD = {'bowl': (0.6, 0.7, 0.8, 14), 'waves': (0.4, 0.6, 1.0, 12), 'sharp': (0.4, 0.6, 1.0, 11), 'walls': (0.4, 0.6, 1.0, 12),
       'switch': (0.4, 0.6, 1.0, 12), 'over': (0.4, 0.6, 1.2, 11), 'sym': (0.4, 0.6, 1.0, 9), 'dial': (0.5, 0.6, 1.4, 20),
       'twist': (0.4, 0.7, 3.2, 14)}

def cut(): return 'full'

def vo_meta():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'audio', 'vo_rugged', 'meta.json')
    return json.load(open(p)) if os.path.exists(p) else {}

def build():
    """-> (beats [(beat, t0, t1)], cues {cid: (t0, dur, line)}, total)."""
    meta = vo_meta(); beats, cues, t = [], {}, 0.0
    for b in PAD:
        lead, gap, tail, mn = PAD[b]; t0 = t; tc = t + lead
        for beat, cid, _, line in CUES:
            if beat != b: continue
            dur = meta[cid].get('dur_fast', meta[cid]['dur']) if cid in meta else len(line.split()) / 2.9
            cues[cid] = (tc, dur, line); tc += dur + gap
        t1 = max(t0 + mn, tc - gap + tail); beats.append((b, t0, t1)); t = t1
    return beats, cues, t

BEATS, CUE_T, TOTAL = build()

def beat_at(t):
    for b, t0, t1 in BEATS:
        if t0 <= t < t1: return b, t - t0, t1 - t0, t0
    b, t0, t1 = BEATS[-1]; return b, t - t0, t1 - t0, t0

def local(cid, beat_t0):
    return CUE_T[cid][0] - beat_t0 if cid in CUE_T else 99.0

def word_t(cid, T0, w):
    """Beat-local time at which word `w` of cue `cid` is spoken (by character share of the line)."""
    if cid not in CUE_T: return 99.0
    t0, dur, ln = CUE_T[cid]; i = ln.lower().find(w.lower())
    return t0 - T0 + dur * max(i, 0) / len(ln)

def caption_at(t):
    for cid, (t0, dur, line) in CUE_T.items():
        if t0 - 0.1 <= t < t0 + dur + 0.25: return line, min(max((t - t0) / dur, 0.0), 0.999)
    return '', 0.0
