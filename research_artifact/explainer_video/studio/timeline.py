"""The ONLY place timing lives.
BEATS: (id, code_start_s, code_duration_s, chrome title, provenance badge). Beat draw code is
written in *code time* (lt = 0..code_duration).
HOLDS: narration-driven extensions. (a, b, extra): the code-time span [a, b] is played
slowed down over (b - a + extra) real seconds. Whole seconds only, so every cut stays on
the 60 BPM music grid. Effective (real) timing = code timing + holds."""
FPS = 30
BEATS = [
    ('ripple',     0.0, 6.0, 'THE RIPPLE',      'SCHEMATIC'),
    ('detector',   6.0, 8.0, 'THE DETECTOR',    'SCHEMATIC'),
    ('noise',     14.0, 7.0, 'THE NOISE FLOOR', 'SCHEMATIC'),
    ('score',     21.0, 8.0, 'THE SCORE',       'MEASURED'),
    ('knobs',     29.0, 8.0, 'THE SEARCH',      'SCHEMATIC'),
    ('two',       37.0, 9.0, 'THE EVIDENCE',    'MEASURED'),
    ('squeeze',   46.0, 6.0, 'THE LIMIT',       'MEASURED+BOUND'),
    ('landscape', 52.0, 9.0, 'THE LANDSCAPE',   'SURFACE'),
    ('bet',       61.0, 7.0, 'THE BET',         'OFFICIAL'),
]
HOLDS = {
    'score':   (6.0, 7.3, 2.0),   # let "this run sits near +0.44, lower is better" land on the number
    'knobs':   (6.5, 7.2, 1.0),   # "...with roughly four hours to run"
    'two':     (6.7, 8.5, 2.0),   # plateau / case-six numbers spoken after they land
    'squeeze': (3.2, 5.2, 1.0),   # "polish can't close it"
    'bet':     (4.5, 7.0, 1.0),   # end card holds after the last line
}
SEED = 20261015

def eff_dur(i):
    b = BEATS[i]
    return b[2] + HOLDS.get(b[0], (0, 0, 0.0))[2]

STARTS = []
_acc = 0.0
for _i in range(len(BEATS)):
    STARTS.append(_acc); _acc += eff_dur(_i)
TOTAL = _acc

def warp(beat_id, lr):
    """real local seconds -> code local seconds."""
    if beat_id not in HOLDS: return lr
    a, b, extra = HOLDS[beat_id]
    if lr <= a: return lr
    if lr >= b + extra: return lr - extra
    return a + (lr - a) * (b - a) / (b - a + extra)

def unwarp(beat_id, lc):
    """code local seconds -> real local seconds."""
    if beat_id not in HOLDS: return lc
    a, b, extra = HOLDS[beat_id]
    if lc <= a: return lc
    if lc >= b: return lc + extra
    return a + (lc - a) * (b - a + extra) / (b - a)

def beat_index(beat_id):
    return [b[0] for b in BEATS].index(beat_id)

def start_of(beat_id):
    return STARTS[beat_index(beat_id)]

def beat_at(t):
    """-> (index, beat tuple, code-local time)."""
    for i, b in enumerate(BEATS):
        if t < STARTS[i] + eff_dur(i) or i == len(BEATS) - 1:
            return i, b, warp(b[0], t - STARTS[i])
